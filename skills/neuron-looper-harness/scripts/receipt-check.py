#!/usr/bin/env python3
"""receipt-check.py — read-only check of a spec's Gate 2 testify receipts (Python 3.8+ stdlib, any OS).

Usage: python3 receipt-check.py <spec.md> [--slice <slice_id>] [--root <dir>] [--strict] [--phase] [--no-legacy]
       [--frontend-glob <glob> ...]

Reads the fenced `json gate2` / `json gate2-record` blocks (and prose `testify✓` receipts) and checks
that a green Gate 2 really went through `Skill(neuron-looper-testify)`:
  * `receipt.testify` = ✓ needs a coordinate (Skill call `ses_…@HH:MM`, or a commit hash for work recorded by
    commit) and a `plan_card` path that exists;
  * every green record names its evidence tier: `evidence_kind` (real | diagram) + `evidence_reason`;
  * `integration` (a front-end/back-end integrated, user-visible surface that can be exercised) needs a real
    screenshot file that exists, or a complete `screenshot_gap` {item, reason, fallback} (WARN, user accepts);
  * any other slice (backend-only, library, framework, not wired up) may use `evidence_kind: diagram` — a
    `diagram` path / spec § (architecture or flow, e.g. mermaid) plus the test results in `evidence`;
  * a prose `testify✓` without a coordinate (`ses_…@HH:MM` or commit hash) counts as `✗ not invoked`.
A backend-only / library / framework slice passes `--strict` with `evidence_kind: diagram` + `evidence_reason`
+ `diagram` + test results in `evidence`; no screenshot and no `screenshot_gap` is asked of it. Frontend paths still require capture evidence on a shortcut.
Non-doc changes require review. T1–T3 require a smoke coordinate. Only a non-integrated
docs / config / eligible tweak may use reasoned `testify n/a` and omit Gate 3.
A green record with T2/T3, smoke ✓ or bugfix (bugfix=true or work_kind/kind/type=bugfix on the record, card or goal)
needs receipt.testcase or prose testcase✓ with a session, commit or existing .case.json file,
or testcase n/a with a reason. Missing write-back warns and becomes an ERROR under strict mode
for state-head receipt-schema v82+ or filename dates from 2026-12-25. Older specs only warn
when --strict is explicit.
`--phase` reads the state head `阶段` and checks the legal chain brainstorm → spec → engineering → testify →
gates → ship → close: the cards each phase needs (goal-card · gate1 with `grounding` · gate2 · gate2-record ·
gate3 pass), `Genome alignment`, pm / brainstorm receipts, tweak size limits. A missing or unknown `阶段` is
a WARN telling the agent to set `阶段: brainstorm` and restart in the discussion lane.
The header phase gates / ship / close or `状态` 已收口 turns strict on automatically.
Legacy exemption: a spec with no `receipt-schema: v81` state-head row whose file name carries a date before
2026-12-08 gets warnings only — even in auto-strict phases; new specs carry the row (`--no-legacy` ignores it).
`goal-card.batch` ≥ 3 needs `crew✓@…` (or `crew n/a: <reason>`); a `gate2` whose `smoke_recipe` names a remote
node (`remote_node` field, or ssh / remote host wording) needs `debug✓@…` (or `debug n/a: <reason>`).
Slice records: every level-2 heading carrying a slice id (`S<n>`) and a record word (记录 / 汇报 / 收口 / record /
report) is a slice close record whatever it is called; one already covered by a `gate2-record` is checked above, any other
(a prose record) must carry `screenshot ✓ <path>` (or an image path that exists) · `screenshot_gap: <item · reason ·
fallback>` (WARN, user accepts) · `screenshot N/A <reason>` / `evidence_kind: diagram` + `evidence_reason: <why>`.
A record whose text names a frontend path (default globs, extend with `--frontend-glob` or a state-head
`frontend-globs` row) or opens a `前端 / Frontend / UI` bullet may not use N/A or diagram: no screenshot or gap = ERROR.
A `gate2-record` marked `integration: false` whose card / record names a frontend path needs the same screenshot or gap.
Default mode reports gaps in older specs as WARN; `--strict` (slice exit / close) turns them into ERROR.
Never writes. Exit: 0 no ERROR · 1 at least one ERROR · 2 usage / unreadable file.
Manual fallback when Python is unavailable: read the same fields by hand (gate-contracts.md § gate2-record).
"""
import fnmatch
import json
import os
import re
import sys

FENCE = re.compile(r"^```[ \t]*json[ \t]+([A-Za-z0-9_-]+)[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
ANY_FENCE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
COORD = re.compile(r"ses_[A-Za-z0-9]+@\d{1,2}:\d{2}|(?<![0-9A-Za-z])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![0-9A-Za-z])")
KINDS = ("real", "diagram", "prototype")
GAP_KEYS = ("item", "reason", "fallback")
PHASES = ("brainstorm", "spec", "engineering", "testify", "gates", "ship", "close")
ALIASES = {"entry": "spec", "discussion": "brainstorm", "build": "engineering"}
STRICT_PHASES = ("gates", "ship", "close")
ALIGN_OK = re.compile(r"(?:.+\.md\s+)?OK(?:\s+\(\d+ rows?\)|\s+\(by hand, [^()]+\))?")
HEAD = re.compile(r"^##[ \t]*▶[ \t]*状态头[^\n]*\n(.*?)(?=^##[ \t]|\Z)", re.S | re.M)
CALL_ROLES = ("testify", "smoke", "harness", "engineering", "pm", "brainstorm", "crew", "testcase", "debug", "grounding")
ROLE_MARK = re.compile(r"(?<![\w-])(%s)✓" % "|".join(CALL_ROLES))
SCHEMA_DATE = "2026-12-08"
TESTCASE_DATE = "2026-12-25"
TESTCASE_MARK = re.compile(r"(?<![\w-])testcase✓\s*[:：]?\s*@?\s*`?((?:commit\s+`?)?[^\s`,，、;；|）)]+)", re.I)
TESTCASE_NA = re.compile(r"(?<![\w-])testcase\s*[:：]?\s*n/a\s*([(（:：])", re.I)
TESTCASE_ANGLE = re.compile(r"<[^\s<>][^<>]*>")
TESTCASE_PLACEHOLDER = re.compile(rf"{TESTCASE_ANGLE.pattern}|\b(?:TODO|TBD)\b|待填", re.I)
# Keep <reason | description> intact without consuming the next field after <10ms.
TESTCASE_FIELD = re.compile(rf"(?:(?!<[\d=]){TESTCASE_ANGLE.pattern}|[^|;；])*")
REMOTE = re.compile(r"\b(ssh|scp)\b|remote[ -](node|host|machine|desktop|terminal)|--node\b|\bnode[- ]?id\b", re.I)
FRONT_GLOBS = ("*frontend*/*", "web/*", "*/web/*", "ui/*", "*/ui/*", "*.tsx", "*.jsx", "*.vue", "*.svelte", "*.css", "*.scss")
PATH_TOKEN = re.compile(r"[\w.@~+-]+(?:/[\w.@~+-]+)+/?|[\w-]+\.(?:tsx|jsx|vue|svelte|css|scss|html)\b")
FRONT_LABEL = re.compile(r"^[ \t]*[-*][ \t]*\**[ \t]*(?:前端|frontend|front-end|UI(?![A-Za-z]))", re.I | re.M)
SLICE_HEAD = re.compile(r"^##[ \t]+([^\n]*)$", re.M)
REC_WORD = re.compile(r"记录|汇报|收口|record|report", re.I)
SLICE_ID = re.compile(r"(?<![A-Za-z0-9])S(\d+)([a-z]?)(?![A-Za-z0-9])")
SLICE_RANGE = re.compile(r"S(\d+)[ \t]*[–—~～-][ \t]*S?(\d+)")
SHOT_OK = re.compile(r"screenshots?[ \t]*(?:✓|✔|OK\b)[ \t]*[:：]?[ \t]*([^\s,，;；]+)", re.I)
SHOT_NA = re.compile(r"screenshots?[ \t]*N/A[ \t]*[:：—–-]*[ \t]*([^\n]+)", re.I)
SHOT_GAP = re.compile(r"screenshot[_ ]gap[ \t]*[:：]?[ \t]*([^\n]+)", re.I)
SHOT_DIR = re.compile(r"[\w./@~+-]*(?:screenshots?|截图)[\w.-]*/")
EVID_WORD = re.compile(r"截图|screenshot|真机|evidence|证据", re.I)
IMG = re.compile(r"[\w./@~+-]+\.(?:png|jpe?g|webp|gif)\b", re.I)
KIND_DIAG = re.compile(r"evidence_kind[ \t]*[:：=][ \t]*[\"']?diagram", re.I)
KIND_WHY = re.compile(r"evidence_reason[ \t]*[:：=][ \t]*[\"']?([^\n\"']{3,})", re.I)
RESTART = "set `阶段: brainstorm` and restart in the discussion lane"


class Report:
    def __init__(self, strict):
        self.strict = strict
        self.auto = False
        self.legacy = False
        self.errors = []
        self.warns = []
        self.globs = FRONT_GLOBS

    def error(self, msg):
        self.errors.append(msg)

    def gap(self, msg):  # a legacy gap: WARN by default, ERROR under --strict
        (self.errors if self.strict else self.warns).append(msg)

    def warn(self, msg):
        self.warns.append(msg)


def resolver(spec, root):
    bases = [os.path.dirname(os.path.abspath(spec))]
    for _ in range(5):
        bases.append(os.path.dirname(bases[-1]))
    bases += [b for b in (root, os.getcwd()) if b]

    def find(path, file_only=False):
        exists = os.path.isfile if file_only else os.path.exists
        return any(exists(os.path.join(b, path)) for b in bases)
    return find


def blocks(text):
    out = []
    for m in FENCE.finditer(text):
        try:
            out.append((m.group(1), json.loads(m.group(2))))
        except ValueError as exc:
            out.append((m.group(1), exc))
    return out


def nonempty(v):
    return isinstance(v, str) and v.strip() != ""


def head_values(text, key):
    m = HEAD.search(text)
    if not m:
        return []
    pat = re.compile(r"^(?:[-*][ \t]*%s[ \t]*[:：][ \t]*([^\r\n]+)|\|[ \t]*%s[ \t]*\|[ \t]*([^|\r\n]+)\|)" % (key, key), re.M)
    return [(x.group(1) or x.group(2)).replace("`", "").replace("*", "").strip() for x in pat.finditer(m.group(1))]


def header(text):
    """(phase or None, phase_raw_list, status or '', list of alignment verdicts) from the state head."""
    raw = head_values(text, "阶段") + head_values(text, "阶段规则")
    phase = None
    if len(raw) == 1:
        v = ALIASES.get(raw[0], raw[0])
        phase = v if v in PHASES else None
    status = (head_values(text, "状态") or [""])[0]
    align = head_values(text, "Genome alignment")
    section = HEAD.search(text)
    source = section.group(1) if section else ANY_FENCE.sub("", text)
    align.extend(v.strip() for v in re.findall(r"^Genome alignment[ \t]*[:：][ \t]*(.*)$", source, re.M))
    return phase, raw, status, align


def spec_date(spec):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(spec))
    return m.group(1) if m else ""


def testcase_schema(text):
    versions = head_values(text, "receipt-schema")
    section = HEAD.search(text)
    if section:
        bare = re.findall(r"^receipt-schema[ \t]*[:：]([^\r\n]+)$", section.group(1), re.M)
        versions.extend(v.replace("`", "").replace("*", "").strip() for v in bare)
    return any(re.fullmatch(r"v\d+", v, re.I) and int(v[1:]) >= 82 for v in versions)


def legacy_spec(text, spec, off):
    """A spec predating the v81 receipt schema: no `receipt-schema: v81` header row and a file date before 2026-12-08."""
    if off or any(v.lower().startswith("v8") for v in head_values(text, "receipt-schema")):
        return False
    return "" < spec_date(spec) < SCHEMA_DATE


def shortcut_allowed(kind, card, rec):
    return (kind in ("docs", "config") or card.get("change_tier") == "tweak") and not (
        card.get("integration") or rec.get("integration"))


def check_tweak(card, rep):
    if card.get("change_tier") != "tweak":
        return
    size = card.get("slice")
    limits = {"files": (1, 2), "net_lines": (1, 50), "mechanisms": (0, 0)}
    if not isinstance(size, dict) or any(type(size.get(k)) is not int or not lo <= size[k] <= hi
                                         for k, (lo, hi) in limits.items()):
        rep.error("gate2: tweak requires explicit slice size: 1–2 files, 1–50 net_lines, 0 mechanisms")
    if card.get("integration"):
        rep.error("gate2: an integration slice cannot be a tweak")


def frontend_hit(text, globs):
    """First path-like token in text matching a frontend glob (a dir token matches as `dir/`), else None."""
    for tok in PATH_TOKEN.findall(text):
        t = tok.lstrip("./")
        if t and any(fnmatch.fnmatch(t, g) or fnmatch.fnmatch(t.rstrip("/") + "/", g) for g in globs):
            return tok
    return None


def slice_keys(heading):
    """Slice ids (S3, S1b, a range S37–S42 expanded) named by a heading."""
    keys = {"S%s%s" % (a, b) for a, b in SLICE_ID.findall(heading)}
    for lo, hi in SLICE_RANGE.findall(heading):
        if 0 <= int(hi) - int(lo) <= 100:
            keys.update("S%d" % n for n in range(int(lo), int(hi) + 1))
    return keys


def filled(v):
    v = (v or "").strip().strip("`.)）")
    return len(v) >= 2 and not v.startswith("<")


def check_slice_records(text, records, rep, find):
    """Prose slice records (a heading like `## S<n> … 记录`): each needs its screenshot / N/A / gap line."""
    covered = set()
    for sid in records:
        m = SLICE_ID.search(str(sid))
        if m:
            covered.add("S%s%s" % m.groups())
    prose = ANY_FENCE.sub("", text)
    heads = list(SLICE_HEAD.finditer(prose))
    secs = []
    for i, h in enumerate(heads):
        secs.append((h.group(1), prose[h.end():(heads[i + 1].start() if i + 1 < len(heads) else len(prose))]))

    def sibling_shots(keys):
        """Screenshots of a sibling heading of the same slice / range: title has a screenshot / evidence word, body a path."""
        out = []
        for t, b in secs:
            if REC_WORD.search(t) and not EVID_WORD.search(t):
                continue
            if EVID_WORD.search(t) and keys & slice_keys(t):
                out += [p for p in IMG.findall(b)] + [d for d in SHOT_DIR.findall(b) if not IMG.search(d)]
        return out

    for title, body in secs:
        keys = slice_keys(title)
        if not keys or not REC_WORD.search(title) or keys <= covered:
            continue
        tag = "slice record `%s`" % title.strip()[:50]
        shots = [m.group(1).strip("`") for m in SHOT_OK.finditer(body) if filled(m.group(1))]
        shots += IMG.findall(body)
        shots += [d.rstrip("/") for d in SHOT_DIR.findall(body) if not IMG.search(d)]
        gap = [m.group(1) for m in SHOT_GAP.finditer(body) if filled(m.group(1))]
        na = [m.group(1) for m in SHOT_NA.finditer(body) if filled(m.group(1))]
        diagram = bool(KIND_DIAG.search(body)) and any(filled(m.group(1)) for m in KIND_WHY.finditer(body))
        front = frontend_hit(body, rep.globs) or ("a 前端 / Frontend / UI bullet" if FRONT_LABEL.search(body) else None)
        if not shots:
            shots = [p.rstrip("/\\") for p in sibling_shots(keys)]
        if shots:
            miss = [p for p in shots if not find(p)]
            if len(miss) == len(shots):
                rep.gap("%s: screenshot %r not found" % (tag, miss[0]))
        elif gap:
            rep.warn("%s: no real screenshot — gap accepted only by the user: %s" % (tag, gap[0].strip()))
        elif front:
            rep.error("%s: touches the frontend (%s) but has no `screenshot ✓ <path>` and no `screenshot_gap` — N/A or a diagram "
                      "cannot close a visible-surface slice" % (tag, front))
        elif not (na or diagram):
            rep.gap("%s: no `screenshot ✓ <path>` / `screenshot N/A <reason>` line (slice-exit checklist, status-report §3)" % tag)


def testcase_coord(value, find):
    if not nonempty(value) or TESTCASE_PLACEHOLDER.search(value):
        return False
    coord = value.strip()
    commit = re.fullmatch(r"(?i:commit)\s+`?([0-9a-f]+)`?", coord)
    if commit:
        return bool(COORD.fullmatch(commit.group(1)))
    return bool(COORD.fullmatch(coord) or (coord.endswith(".case.json") and find(coord, file_only=True)))


def testcase_mark(line, find):
    return any(testcase_coord(coord.rstrip(".。!！"), find) for coord in TESTCASE_MARK.findall(line))


def testcase_reason(value):
    return nonempty(value) and not TESTCASE_PLACEHOLDER.search(value) and any(c.isalnum() for c in value)


def testcase_prose_reason(line):
    na = TESTCASE_NA.search(line)
    if not na:
        return ""
    opening = na.group(1)
    if opening in ":：":
        reason = TESTCASE_FIELD.match(line, na.end()).group()
    else:
        closing = ")" if opening == "(" else "）"
        depth = 1
        for i in range(na.end(), len(line)):
            if line[i] == opening:
                depth += 1
            elif line[i] == closing:
                depth -= 1
                if not depth:
                    break
        else:
            return ""
        reason = line[na.end():i]
    # An adjacent receipt cannot supply a reason or split a placeholder.
    return re.split(r"\b[\w-]+[✓✗]", TESTCASE_ANGLE.sub("<...>", reason), maxsplit=1)[0]


def testcase_prose(prose, records, find):
    """Scope prose before --slice filtering so a sibling's receipt cannot be borrowed."""
    default = next(iter(records)) if len(records) == 1 else None
    owner = default
    owners = {}
    for sid, rec in records.items():
        for key in slice_keys(sid or str(rec.get("slice", ""))):
            owners[key] = sid if key not in owners else None
    covered = set()
    for line in prose.splitlines():
        heading = re.match(r"^(#{2,3})[ \t]+(.*)$", line)
        if heading:
            keys = slice_keys(heading.group(2))
            if keys:
                owner = owners.get(next(iter(keys))) if len(keys) == 1 else None
            elif heading.group(1) == "##":
                owner = default
        if owner is None or "testcase" not in line.lower():
            continue
        line = re.sub(r"<br\s*/?>", " | ", line, flags=re.I)
        if testcase_mark(line, find) or testcase_reason(testcase_prose_reason(line)):
            covered.add(owner)
    return covered


def needs_testcase(rec, card, goal, receipt):
    if rec.get("result") != "green":
        return False
    smoke = receipt.get("smoke")
    if rec.get("tier") in ("T2", "T3") or (isinstance(smoke, dict) and smoke.get("status") == "✓"):
        return True
    return any(src.get("bugfix") is True or any(str(src.get(k)).strip().lower() == "bugfix"
               for k in ("work_kind", "kind", "type")) for src in (rec, card, goal))


def testcase_receipt(value, find):
    return isinstance(value, dict) and (
        (value.get("status") == "✓" and testcase_coord(value.get("coordinate"), find)) or
        (value.get("status") == "n/a" and testcase_reason(value.get("reason"))))


def record_tag(rec):
    return "gate2-record[%s]" % (rec.get("slice_id") or rec.get("slice") or "?")


def check_record(rec, card, rep, find, work_kind):
    tag = record_tag(rec)
    if rec.get("result") != "green":
        rep.gap("%s: result must be green, got %r" % (tag, rec.get("result")))
        return False
    eligible = shortcut_allowed(work_kind, card, rec)
    integration = bool(card.get("integration") or rec.get("integration"))
    receipt = rec.get("receipt") if isinstance(rec.get("receipt"), dict) else {}
    t = receipt.get("testify")
    skipped = isinstance(t, dict) and t.get("status") == "n/a"
    if not isinstance(t, dict) or t.get("status") not in ("✓", "n/a"):
        rep.error("%s: green record without receipt.testify ✓ (testify not invoked)" % tag)
    elif skipped:
        if not nonempty(t.get("reason")):
            rep.error("%s: testify n/a without a reason" % tag)
        elif integration:
            rep.error("%s: an integration slice cannot skip testify" % tag)
        elif not eligible:
            rep.error("%s: only a docs / config / tweak slice may record testify n/a" % tag)
    else:
        coord = t.get("coordinate")
        if not isinstance(coord, str) or not COORD.search(coord):
            rep.gap("%s: testify coordinate %r is neither ses_…@HH:MM nor a commit hash (✗ not invoked)" % (tag, coord))
        card_path = t.get("plan_card")
        if not nonempty(card_path):
            rep.gap("%s: receipt.testify.plan_card missing" % tag)
        elif not find(card_path, file_only=True):
            rep.gap("%s: plan_card %r not found" % (tag, card_path))
    smoke = receipt.get("smoke")
    tier = rec.get("tier")
    if tier not in ("T0", "T1", "T2", "T3"):
        rep.gap("%s: missing or invalid test tier" % tag)
    if not isinstance(smoke, dict) or not (
            (smoke.get("status") == "✓" and COORD.search(str(smoke.get("coordinate", "")))) or
            (tier == "T0" and smoke.get("status") == "n/a" and nonempty(smoke.get("reason")))):
        rep.gap("%s: receipt.smoke needs ✓ with coordinate (T0 may use n/a with reason)" % tag)
    review = receipt.get("review")
    if work_kind != "docs":
        if not isinstance(review, dict) or review.get("status") not in ("✓", "skipped (user)"):
            rep.gap("%s: receipt.review missing (independent review ✓ or `skipped (user)`)" % tag)
        elif not (COORD.search(str(review.get("coordinate", ""))) or find(str(review.get("coordinate", "")) or "\0")):
            rep.gap("%s: review coordinate %r is no session, commit or existing file" % (tag, review.get("coordinate")))
    if not nonempty(rec.get("evidence")):
        rep.error("%s: green receipt needs `evidence` (the test results)" % tag)
    if not eligible and not nonempty(rec.get("distill")):
        rep.gap("%s: distill missing (`<n> lessons → <where>` or `none: <reason>`)" % tag)
    shot, gap = rec.get("screenshot"), rec.get("screenshot_gap")
    gap_ok = isinstance(gap, dict) and all(nonempty(gap.get(k)) for k in GAP_KEYS)
    blob = " ".join(str(v) for src in (card, rec) for k, v in src.items()
                    if k in ("slice", "files", "changed_files", "module", "smoke_recipe", "recipe", "proof", "evidence"))
    hit = frontend_hit(blob.replace("\\", "/"), rep.globs)
    visible = integration or hit or card.get("screenshot_required") or rec.get("screenshot_required")
    if nonempty(shot):
        if not find(shot, file_only=True):
            rep.gap("%s: screenshot %r not found" % (tag, shot))
    elif visible:
        if gap_ok:
            rep.warn("%s: no real screenshot — gap accepted only by the user: item=%s · reason=%s · fallback=%s"
                     % (tag, gap["item"], gap["reason"], gap["fallback"]))
        else:
            surface = "marked integration false but names a frontend path (%s)" % hit if hit and not integration else "visible slice"
            rep.error("%s: %s without a screenshot or a complete screenshot_gap {item, reason, fallback}" % (tag, surface))
    if skipped and eligible:
        return True
    kind = rec.get("evidence_kind")
    if kind is None:
        rep.gap("%s: evidence_kind missing (real | diagram)" % tag)
    elif kind not in KINDS:
        rep.error("%s: evidence_kind %r not in %s" % (tag, kind, "/".join(KINDS)))
    elif kind == "prototype":
        rep.error("%s: a prototype never closes Gate 2 (use real or diagram)" % tag)
    if kind is not None and not nonempty(rec.get("evidence_reason")):
        rep.gap("%s: evidence_reason missing (why this evidence tier)" % tag)
    if integration:
        if kind == "diagram" and not gap_ok:
            rep.error("%s: a front-end/back-end integrated slice needs real evidence, not a diagram" % tag)
    elif kind == "diagram":
        d = rec.get("diagram")
        if not nonempty(d):
            rep.error("%s: evidence_kind=diagram needs `diagram` (path or spec § of the architecture / flow diagram)" % tag)
        elif "§" not in d and not find(d):
            rep.gap("%s: diagram %r not found" % (tag, d))
    return False


def check_cards(found, text, rep, phase, shortcut, align):
    goal, g1, g2, g3 = (found.get(k) for k in ("goal-card", "gate1", "gate2", "gate3"))
    tier = (g2 or {}).get("change_tier")
    if g3 is not None and rep.strict and g3.get("verdict") != "pass":
        rep.error("gate3 verdict is %s, not pass — roll back to engineering" % g3.get("verdict"))
    if g3 is not None and (g3.get("verdict") not in ("pass", "fail", "no_power") or not nonempty(g3.get("gear"))
                           or not COORD.search(str(g3.get("coordinate", "")))):
        rep.error("gate3: needs verdict pass|fail|no_power, gear and a ses_…@HH:MM / commit coordinate")
    batch = (goal or {}).get("batch")
    if isinstance(batch, int) and batch >= 3 and not re.search(r"crew✓[^\n]*(%s)|crew n/a:" % COORD.pattern, text):
        rep.gap("goal-card batch=%d (≥3 independent issues): no `crew✓@<coordinate>` (or `crew n/a: <reason>`) — run neuron-looper-crew" % batch)
    recipe = str((g2 or {}).get("smoke_recipe", ""))
    if (nonempty((g2 or {}).get("remote_node")) or REMOTE.search(recipe)) and \
            not re.search(r"debug✓[^\n]*(%s)|debug n/a:" % COORD.pattern, text):
        rep.gap("gate2 smoke_recipe names a remote node: no `debug✓@<coordinate>` (or `debug n/a: <reason>`) — run neuron-looper-debug")
    if phase is None:
        return
    idx = PHASES.index(phase)
    if idx >= 1 and goal is None:
        rep.gap("phase %s: no goal-card" % phase)
    if idx >= 2:
        if g1 is None or g2 is None:
            rep.error("phase %s: gate1 / gate2 card missing — the slice has not passed Gate 1 / Gate 2 alignment" % phase)
        if g1 is not None:
            gr = str(g1.get("grounding", ""))
            if not (COORD.search(gr) or gr.startswith("n/a")):
                rep.gap("gate1: grounding missing (`neuron-looper-bg-memory` call coordinate, or `n/a: <reason>`)")
        if not align:
            rep.error("phase %s: state head has no `Genome alignment:` line" % phase)
        if (g2 or {}).get("integration") and not re.search(r"pm✓[^\n]*(%s)|pm n/a" % COORD.pattern, text):
            rep.gap("integration slice: no `pm✓@<coordinate>` (or `pm n/a: <reason>`) — run neuron-looper-pm for a new user-visible surface")
        if tier == "paradigm" and not re.search(r"brainstorm✓[^\n]*(%s)" % COORD.pattern, text):
            rep.gap("paradigm slice: no `brainstorm✓@<coordinate>`")
    if idx >= 4 and "gate2-record" not in found:
        rep.error("phase %s: no gate2-record — engineering cannot jump past testify" % phase)
    if idx >= 5 and g3 is None and not shortcut:
        rep.error("phase %s: no gate3 verdict card (only reasoned docs / config / tweak shortcuts may omit it)" % phase)


def check(spec, slice_id, root, strict, phase_mode=False, no_legacy=False, globs=()):
    with open(spec, encoding="utf-8") as fh:
        text = fh.read()
    phase, raw, status, align = header(text)
    auto = phase in STRICT_PHASES or "已收口" in status
    rep = Report(strict or auto)
    rep.auto = auto and not strict
    enforce_testcase = spec_date(spec) >= TESTCASE_DATE or testcase_schema(text)
    rep.legacy = legacy_spec(text, spec, no_legacy or enforce_testcase)
    hm = HEAD.search(text)
    heads = [g.strip(" `") for r in (re.findall(r"^\|[ \t]*frontend-globs[ \t]*\|[ \t]*([^|\r\n]+)\|", hm.group(1), re.M) if hm else [])
             for g in r.split(",") if g.strip(" `")]
    rep.globs = FRONT_GLOBS + tuple(globs) + tuple(heads)
    find = resolver(spec, root)
    cards, records, verdicts, found = {}, {}, {}, {}
    current = ""
    goal_cards = 0
    for kind, data in blocks(text):
        if isinstance(data, Exception):
            rep.error("block `%s` is not valid JSON: %s" % (kind, data))
            continue
        if not isinstance(data, dict):
            continue
        if kind in ("gate2", "gate2-record", "gate3") and "slice_id" in data and not nonempty(data["slice_id"]):
            rep.error("%s: invalid slice_id" % kind)
            continue
        if kind in ("goal-card", "gate1"):
            found[kind] = data
        if kind == "goal-card":
            goal_cards += 1
        if kind == "gate2":
            current = data.get("slice_id", "")
            cards[current] = data
        elif kind == "gate3":
            verdicts[data.get("slice_id", current)] = data
        elif kind == "gate2-record":
            records[data.get("slice_id", "")] = data  # the latest record per slice wins
    if goal_cards > 1 and rep.strict:
        rep.error("%d `goal-card` blocks: exactly one goal-card per spec (merge or remove the extras)" % goal_cards)
    elif goal_cards > 1:
        rep.warn("%d `goal-card` blocks: exactly one goal-card per spec" % goal_cards)
    if (phase_mode or rep.strict) and align and (len(align) != 1 or not ALIGN_OK.fullmatch(align[0])):
        rep.error("Genome alignment %r: exactly one OK verdict required" % align)
    if phase_mode and phase is None:
        rep.warn("phase: state-head `阶段` %s → %s" % ("missing" if not raw else "unknown/duplicate %r" % raw, RESTART))
    prose = ANY_FENCE.sub("", text)
    testcase_slices = testcase_prose(prose, records, find) if enforce_testcase or strict else set()
    all_records = records  # close checks every slice, even under a historical --slice filter
    # A phase transition always belongs to the latest card, even with a historical --slice filter.
    if slice_id is not None:
        if not (phase_mode or auto):
            current = slice_id
        records = {k: v for k, v in records.items() if k in (slice_id, current)}
        if slice_id != current and slice_id not in records:
            rep.gap("no gate2-record for requested slice %s" % slice_id)
    found["gate2"] = cards.get(current)
    found["gate3"] = verdicts.get(current)
    if current in records:
        found["gate2-record"] = records[current]
    if not records or (cards and current not in records):
        rep.gap("no gate2-record for slice %s: Gate 2 has no receipt" % (current or slice_id or "?"))
    for sid, card in cards.items():
        if sid == current or sid in records:
            check_tweak(card, rep)
    shortcut = False
    goal = found.get("goal-card", {})
    for sid, rec in records.items():
        card = cards.get(sid, {})
        work_kind = card.get("work_kind") or goal.get("work_kind")
        receipt = rec.get("receipt") if isinstance(rec.get("receipt"), dict) else {}
        if (enforce_testcase or strict) and sid not in testcase_slices and needs_testcase(rec, card, goal, receipt) and \
                not testcase_receipt(receipt.get("testcase"), find):
            report = rep.gap if enforce_testcase else rep.warn
            report("%s: receipt.testcase needs ✓ with coordinate or n/a with reason" % record_tag(rec))
        skipped = check_record(rec, card, rep, find, work_kind)
        if sid == current:
            shortcut = skipped
    if rep.strict and (phase == "close" or "已收口" in status):
        # Close checks every slice, not only the latest: a historical slice without its receipt,
        # or whose latest Gate 3 verdict is not pass, blocks close.
        for sid in cards:
            if sid not in all_records:
                rep.error("close: slice %s has a gate2 card but no gate2-record" % (sid or "?"))
        for sid in dict.fromkeys([*cards, *verdicts]):
            v = verdicts.get(sid)
            if v is None:
                rec = all_records.get(sid)
                card = cards.get(sid, {})
                t = (rec.get("receipt") or {}).get("testify") if isinstance(rec, dict) and isinstance(rec.get("receipt"), dict) else None
                shortcut = (isinstance(t, dict) and t.get("status") == "n/a" and nonempty(t.get("reason"))
                            and shortcut_allowed(card.get("work_kind") or goal.get("work_kind"), card, rec))
                if rec is not None and not shortcut:
                    rep.error("close: slice %s has no gate3 verdict card (only reasoned docs / config / tweak shortcuts may omit it)" % (sid or "?"))
                continue
            if not isinstance(v, dict):
                continue
            if v.get("verdict") != "pass":
                rep.error("close: slice %s latest gate3 verdict is %s, not pass" % (sid or "?", v.get("verdict")))
            elif not nonempty(v.get("gear")) or not COORD.search(str(v.get("coordinate", ""))):
                rep.error("close: slice %s gate3 verdict needs gear and a ses_…@HH:MM / commit coordinate" % (sid or "?"))
    if slice_id is None:
        check_slice_records(text, records, rep, find)
    check_cards(found, text, rep, phase if phase_mode or rep.strict else None, shortcut, align)
    for no, line in enumerate(prose.splitlines(), 1):
        if "<" in line:
            continue
        for role in sorted(set(ROLE_MARK.findall(line))):
            if not COORD.search(line) and not (role == "testcase" and testcase_mark(line, find)):
                rep.gap("line %d: `%s✓` without a coordinate (ses_…@HH:MM or commit hash) (✗ not invoked)" % (no, role))
        if "workspace✓" in line and not re.search(r"unregistered\s*\d", line):
            rep.gap("line %d: `workspace✓` without workspace-hygiene.py counts" % no)
        if "align✓" in line and not re.search(r"\bOK\b", line):
            rep.gap("line %d: `align✓` without a term-gate verdict" % no)
    if rep.legacy:  # predates the v81 receipt schema: report everything, block nothing
        rep.warns = ["[legacy] " + m for m in rep.errors] + rep.warns
        rep.errors = []
    return rep


def main(argv):
    spec, slice_id, root, strict, phase_mode, no_legacy, i, globs = None, None, None, False, False, False, 0, []
    while i < len(argv):
        a = argv[i]
        if a in ("--slice", "--root", "--frontend-glob") and i + 1 < len(argv):
            if a == "--slice":
                slice_id = argv[i + 1]
            elif a == "--frontend-glob":
                globs.append(argv[i + 1])
            else:
                root = argv[i + 1]
            i += 1
        elif a == "--strict":
            strict = True
        elif a == "--phase":
            phase_mode = True
        elif a == "--no-legacy":
            no_legacy = True
        elif a.startswith("-") or spec:
            print(__doc__.split("\n\n")[0], file=sys.stderr)
            return 2
        else:
            spec = a
        i += 1
    if not spec:
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    try:
        rep = check(spec, slice_id, root, strict, phase_mode, no_legacy, globs)
    except OSError as exc:
        print("receipt-check: cannot read %s: %s" % (spec, exc), file=sys.stderr)
        return 2
    for m in rep.errors:
        print("ERROR " + m)
    for m in rep.warns:
        print("WARN  " + m)
    if rep.legacy:
        print("receipt-check: legacy spec (no `receipt-schema: v81` header row, dated before %s) — errors downgraded to warnings; "
              "add the row to opt in, or pass --no-legacy" % SCHEMA_DATE)
    print("receipt-check: %s (%d error, %d warn)%s" % ("FAIL" if rep.errors else "OK", len(rep.errors), len(rep.warns),
                                                       " [strict%s]" % (" auto: 阶段/状态" if rep.auto else "") if rep.strict else ""))
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
