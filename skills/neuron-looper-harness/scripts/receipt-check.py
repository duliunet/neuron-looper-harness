#!/usr/bin/env python3
"""receipt-check.py — read-only check of a spec's Gate 2 testify receipts (Python 3.8+ stdlib, any OS).

Usage: python3 receipt-check.py <spec.md> [--slice <slice_id>] [--root <dir>] [--strict] [--phase] [--no-legacy]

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
+ `diagram` + test results in `evidence`; no screenshot and no `screenshot_gap` is asked of it. The only
screenshot ERROR is an `integration` (front-end/back-end integrated UI) slice with neither a screenshot nor a
complete `screenshot_gap`.
Every green record of a code slice also needs `receipt.review` and (except docs / config / tweak) `distill`;
`testify n/a` + reason is accepted only for docs / config / tweak slices (the engineering → ship shortcut).
`--phase` reads the state head `阶段` and checks the legal chain brainstorm → spec → engineering → testify →
gates → ship → close: the cards each phase needs (goal-card · gate1 with `grounding` · gate2 · gate2-record ·
gate3 pass), `Genome alignment`, pm / brainstorm receipts, tweak size limits. A missing or unknown `阶段` is
a WARN telling the agent to set `阶段: brainstorm` and restart in the discussion lane.
The header phase gates / ship / close or `状态` 已收口 turns strict on automatically.
Legacy exemption: a spec with no `receipt-schema: v81` state-head row whose file name carries a date before
2026-12-08 gets warnings only — even in auto-strict phases; new specs carry the row (`--no-legacy` ignores it).
`goal-card.batch` ≥ 3 needs `crew✓@…` (or `crew n/a: <reason>`); a `gate2` whose `smoke_recipe` names a remote
node (`remote_node` field, or ssh / remote host wording) needs `debug✓@…` (or `debug n/a: <reason>`).
Default mode reports gaps in older specs as WARN; `--strict` (slice exit / close) turns them into ERROR.
Never writes. Exit: 0 no ERROR · 1 at least one ERROR · 2 usage / unreadable file.
Manual fallback when Python is unavailable: read the same fields by hand (gate-contracts.md § gate2-record).
"""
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
LIGHT_KINDS = ("docs", "ops", "config")
ALIGN_OK = ("OK", "N/A", "MISSING")
ALIGN_BAD = ("DRIFT", "MISSING-TERMS", "UNPARSABLE")
HEAD = re.compile(r"^##[ \t]*▶[ \t]*状态头[^\n]*\n(.*?)(?=^##[ \t]|\Z)", re.S | re.M)
CALL_ROLES = ("testify", "smoke", "harness", "engineering", "pm", "brainstorm", "crew", "testcase", "debug", "grounding")
ROLE_MARK = re.compile(r"(?<![\w-])(%s)✓" % "|".join(CALL_ROLES))
SCHEMA_DATE = "2026-12-08"
REMOTE = re.compile(r"\b(ssh|scp)\b|remote[ -](node|host|machine|desktop|terminal)|--node\b|\bnode[- ]?id\b", re.I)
RESTART = "set `阶段: brainstorm` and restart in the discussion lane"


class Report:
    def __init__(self, strict):
        self.strict = strict
        self.auto = False
        self.legacy = False
        self.errors = []
        self.warns = []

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

    def find(path):
        return any(os.path.exists(os.path.join(b, path)) for b in bases)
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
    """(phase or None, phase_raw_list, status or '', alignment or None) from the state head."""
    raw = head_values(text, "阶段") + head_values(text, "阶段规则")
    phase = None
    if len(raw) == 1:
        v = ALIASES.get(raw[0], raw[0])
        phase = v if v in PHASES else None
    status = (head_values(text, "状态") or [""])[0]
    align = head_values(text, "Genome alignment")
    m = re.search(r"Genome alignment\s*[:：]\s*([A-Z/-]+)", text)
    value = align[0].split()[0] if align else (m.group(1) if m else None)
    return phase, raw, status, value


def legacy_spec(text, spec, off):
    """A spec predating the v81 receipt schema: no `receipt-schema: v81` header row and a file date before 2026-12-08."""
    if off or any(v.lower().startswith("v8") for v in head_values(text, "receipt-schema")):
        return False
    m = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(spec))
    return bool(m) and m.group(1) < SCHEMA_DATE


def light_slice(goal, card):
    kind = (card or {}).get("work_kind") or (goal or {}).get("work_kind")
    return (card or {}).get("change_tier") == "tweak" or kind in LIGHT_KINDS, kind in LIGHT_KINDS


def check_record(rec, card, rep, find, light=False, docs=False):
    sid = rec.get("slice_id") or rec.get("slice") or "?"
    tag = "gate2-record[%s]" % sid
    if rec.get("result") != "green":
        return
    integration = bool((card or {}).get("integration")) or bool(rec.get("integration"))
    receipt = rec.get("receipt") if isinstance(rec.get("receipt"), dict) else {}
    t = receipt.get("testify")
    if not isinstance(t, dict) or t.get("status") not in ("✓", "n/a"):
        rep.error("%s: green record without receipt.testify ✓ (testify not invoked)" % tag)
    elif t.get("status") == "n/a":
        if not nonempty(t.get("reason")):
            rep.error("%s: testify n/a without a reason" % tag)
        elif integration:
            rep.error("%s: an integration slice cannot skip testify" % tag)
        elif not light:
            rep.error("%s: only a docs / config / tweak slice may record testify n/a" % tag)
    else:
        coord = t.get("coordinate")
        if not isinstance(coord, str) or not COORD.search(coord):
            rep.gap("%s: testify coordinate %r is neither ses_…@HH:MM nor a commit hash (✗ not invoked)" % (tag, coord))
        card_path = t.get("plan_card")
        if not nonempty(card_path):
            rep.gap("%s: receipt.testify.plan_card missing" % tag)
        elif not find(card_path):
            rep.gap("%s: plan_card %r not found" % (tag, card_path))
    review = receipt.get("review")
    if not docs:
        if not isinstance(review, dict) or review.get("status") not in ("✓", "skipped (user)"):
            rep.gap("%s: receipt.review missing (independent review ✓ or `skipped (user)`)" % tag)
        elif not (COORD.search(str(review.get("coordinate", ""))) or find(str(review.get("coordinate", "")) or "\0")):
            rep.gap("%s: review coordinate %r is no session, commit or existing file" % (tag, review.get("coordinate")))
    if not light and not nonempty(rec.get("distill")):
        rep.gap("%s: distill missing (`<n> lessons → <where>` or `none: <reason>`)" % tag)
    if light and t and isinstance(t, dict) and t.get("status") == "n/a":
        return
    kind = rec.get("evidence_kind")
    if kind is None:
        rep.gap("%s: evidence_kind missing (real | diagram)" % tag)
    elif kind not in KINDS:
        rep.error("%s: evidence_kind %r not in %s" % (tag, kind, "/".join(KINDS)))
    elif kind == "prototype":
        rep.error("%s: a prototype never closes Gate 2 (use real or diagram)" % tag)
    if kind is not None and not nonempty(rec.get("evidence_reason")):
        rep.gap("%s: evidence_reason missing (why this evidence tier)" % tag)
    shot, gap = rec.get("screenshot"), rec.get("screenshot_gap")
    if integration:
        gap_ok = isinstance(gap, dict) and all(nonempty(gap.get(k)) for k in GAP_KEYS)
        if kind == "diagram" and not gap_ok:
            rep.error("%s: a front-end/back-end integrated slice needs real evidence, not a diagram" % tag)
        if nonempty(shot):
            if not find(shot):
                rep.gap("%s: screenshot %r not found" % (tag, shot))
        elif gap_ok:
            rep.warn("%s: no real screenshot — gap accepted only by the user: item=%s · reason=%s · fallback=%s"
                     % (tag, gap["item"], gap["reason"], gap["fallback"]))
        else:
            rep.error("%s: integration slice without a screenshot or a complete screenshot_gap {item, reason, fallback}" % tag)
    elif kind == "diagram":
        d = rec.get("diagram")
        if not nonempty(d):
            rep.error("%s: evidence_kind=diagram needs `diagram` (path or spec § of the architecture / flow diagram)" % tag)
        elif "§" not in d and not find(d):
            rep.gap("%s: diagram %r not found" % (tag, d))
        if not nonempty(rec.get("evidence")):
            rep.error("%s: evidence_kind=diagram needs `evidence` (the test results)" % tag)
    elif kind == "real" and nonempty(shot) and not find(shot):
        rep.gap("%s: screenshot %r not found" % (tag, shot))


def check_cards(found, text, rep, phase, status, light):
    goal, g1, g2, g3 = (found.get(k) for k in ("goal-card", "gate1", "gate2", "gate3"))
    tier = (g2 or {}).get("change_tier")
    sl = (g2 or {}).get("slice") or {}
    if tier == "tweak" and isinstance(sl, dict) and (
            (sl.get("files") or 0) > 2 or (sl.get("net_lines") or 0) > 50 or (sl.get("mechanisms") or 0) > 0):
        rep.error("gate2: change_tier tweak exceeds ≤2 files / ≤50 net lines / no new mechanism — use slice")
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
        _, _, _, align = header(text)
        if align is None:
            rep.gap("phase %s: state head has no `Genome alignment:` line" % phase)
        elif align in ALIGN_BAD:
            rep.error("Genome alignment %s: align the spec's Terms rows before any spec or code write" % align)
        if (g2 or {}).get("integration") and not re.search(r"pm✓[^\n]*(%s)|pm n/a" % COORD.pattern, text):
            rep.gap("integration slice: no `pm✓@<coordinate>` (or `pm n/a: <reason>`) — run neuron-looper-pm for a new user-visible surface")
        if tier == "paradigm" and not re.search(r"brainstorm✓[^\n]*(%s)" % COORD.pattern, text):
            rep.gap("paradigm slice: no `brainstorm✓@<coordinate>`")
    if idx >= 4 and "gate2-record" not in found:
        rep.error("phase %s: no gate2-record — engineering cannot jump past testify" % phase)
    if idx >= 5 and not light:
        if g3 is None:
            rep.error("phase %s: no gate3 verdict card (only docs / config / tweak slices may go engineering → ship)" % phase)
        elif g3.get("verdict") != "pass":
            rep.error("phase %s: gate3 verdict is %s, not pass — roll back to engineering" % (phase, g3.get("verdict")))


def check(spec, slice_id, root, strict, phase_mode=False, no_legacy=False):
    with open(spec, encoding="utf-8") as fh:
        text = fh.read()
    phase, raw, status, _ = header(text)
    auto = phase in STRICT_PHASES or "已收口" in status
    rep = Report(strict or auto)
    rep.auto = auto and not strict
    rep.legacy = legacy_spec(text, spec, no_legacy)
    find = resolver(spec, root)
    cards, records, found = {}, {}, {}
    for kind, data in blocks(text):
        if isinstance(data, Exception):
            rep.error("block `%s` is not valid JSON: %s" % (kind, data))
            continue
        if not isinstance(data, dict):
            continue
        found[kind] = data  # the latest block of each kind
        if kind == "gate2":
            cards[data.get("slice_id", "")] = data
        elif kind == "gate2-record":
            records[data.get("slice_id", "")] = data  # the latest record per slice wins
    if phase_mode and phase is None:
        rep.warn("phase: state-head `阶段` %s → %s" % ("missing" if not raw else "unknown/duplicate %r" % raw, RESTART))
    if slice_id is not None:
        records = {k: v for k, v in records.items() if k == slice_id}
    if not records:
        rep.gap("no gate2-record%s: Gate 2 has no receipt" % (" for slice %s" % slice_id if slice_id else ""))
    for sid, rec in records.items():
        card = cards.get(sid) or (cards.get("") if len(cards) == 1 else None)
        light, docs = light_slice(found.get("goal-card"), card)
        check_record(rec, card, rep, find, light, docs)
    light, _ = light_slice(found.get("goal-card"), found.get("gate2"))
    check_cards(found, text, rep, phase if phase_mode else None, status, light)
    prose = ANY_FENCE.sub("", text)
    for no, line in enumerate(prose.splitlines(), 1):
        if "<" in line:
            continue
        for role in sorted(set(ROLE_MARK.findall(line))):
            if not COORD.search(line):
                rep.gap("line %d: `%s✓` without a coordinate (ses_…@HH:MM or commit hash) (✗ not invoked)" % (no, role))
        if "workspace✓" in line and not re.search(r"unregistered\s*\d", line):
            rep.gap("line %d: `workspace✓` without workspace-hygiene.py counts" % no)
        if "align✓" in line and not any(v in line for v in ALIGN_OK + ALIGN_BAD):
            rep.gap("line %d: `align✓` without a term-gate verdict" % no)
    if rep.legacy:  # predates the v81 receipt schema: report everything, block nothing
        rep.warns = ["[legacy] " + m for m in rep.errors] + rep.warns
        rep.errors = []
    return rep


def main(argv):
    spec, slice_id, root, strict, phase_mode, no_legacy, i = None, None, None, False, False, False, 0
    while i < len(argv):
        a = argv[i]
        if a in ("--slice", "--root") and i + 1 < len(argv):
            if a == "--slice":
                slice_id = argv[i + 1]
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
        rep = check(spec, slice_id, root, strict, phase_mode, no_legacy)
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
