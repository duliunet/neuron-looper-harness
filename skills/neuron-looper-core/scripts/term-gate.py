#!/usr/bin/env python3
"""term-gate.py — read-only checker for a project's term table (the project "genome").

Python 3.8+ standard library only; runs on Linux, macOS and Windows. Reads files (and `git show`
for the base revision); writes nothing; no network; never prints file bodies beyond path:line hits.
Rules: neuron-looper-core/references/term-pointers.md (§7 gate items). Items 1, 2, 5–8 stay manual;
this script covers 3, 4 (with --spec), 9–15 (and the entry-scan warning). Item 16 is retired: specs are agent-to-agent
and may cite IDs.

Usage: term-gate.py <prefix.genome.md|terms.md> [--spec FILE]... [--spec-dir DIR] [--code-root DIR]... [--base REV] [--impact Txx]
       term-gate.py --workspace DIR [--prefix P] [--skills-root DIR]... [--summary]
Callers resolve the path: prefer <inst>/references/<prefix>.genome.md, fall back to terms.md if the instance is not yet renamed.
  --spec FILE          the working spec: checked for section basis lines (names or IDs), the plan table, IDs of missing / retired rows,
                       and — item 4 — its embedded Terms table row for row against the genome
  --spec-dir DIR       every spec-*.md of the milestone: checked only for entry-scan state; used by --impact and dangling-row warnings
  --code-root DIR      code trees to check for `see Txx` pointers
  --base REV           git revision to compare the table against for propagation (default HEAD)
  --impact Txx         print the impact list of a term (descendants + every place citing them), then exit 0
  --workspace DIR      resolve the genome from DIR/.vscode/skills (or configured skill roots) and the working spec from
                       DIR/.vscode/docs/<prefix>/.active-spec; --prefix defaults to DIR/.vscode/docs/.active-prefix
  --prefix P           project prefix for --workspace
  --skills-root DIR    skills root to search (repeatable); default: NEURON_LOOPER_SKILLS_ROOTS
                       (os.pathsep-separated), else the workspace roots and common agent roots
  --summary            print only the per-spec Genome alignment line and the final verdict
Exit: 0 PASS (warnings allowed) · 1 FAIL · 2 usage error. Old-format tables (no 类别 column) → SKIP, exit 0.
"""
import os
import re
import subprocess
import sys

FIELDS = ("name", "cat", "kind", "par", "status", "src", "alias", "test", "method", "thr", "def")
HEADER_KEYS = {
    "术语": "name", "名称": "name", "Term": "name", "Name": "name",
    "类别": "cat", "Category": "cat",
    "根/长": "kind", "根长": "kind", "Root/Grown": "kind",
    "父词": "par", "Parents": "par", "Parent": "par",
    "状态": "status", "Status": "status",
    "来源": "src", "Source": "src",
    "旧称": "alias", "Former names": "alias", "Aliases": "alias",
    "核对测试": "test", "Check test": "test",
    "判法": "method", "Decision method": "method",
    "阈值": "thr", "Thresholds": "thr",
    "定义": "def", "Definition": "def",
}
ID_RE = re.compile(r"\bT[0-9]{2,}\b")
CATEGORIES = {"需求", "need", "Need", "架构", "architecture", "Architecture", "算法", "algorithm", "Algorithm",
              "理论", "theory", "Theory", "逻辑", "logic", "Logic", "约束", "constraint", "Constraint"}
EXEMPT_TITLES = {
    "状态头", "待你决定", "术语与口径", "术语与定义", "术语表", "目标与进度",
    "用户既有决定", "用户既有决定清单", "开发计划", "决定清单", "结论记录",
    "追记", "记录", "轮次台账",
    "state head", "awaiting you", "pending decisions", "terms",
    "terms & definitions", "terms and definitions", "goals and progress",
    "standing decisions", "development plan", "decision list",
    "conclusion record", "postscript", "record", "records", "round ledger",
}
PLAN_TITLES = {"开发计划", "development plan"}
LEADING_MARKER_RE = re.compile(r"^(?:[\u25b6\u23f3\u2605\u2606\U0001f4cc\U0001f512\U0001f9fe\u2022\-\*]+\s*)+")
# Trailing notes: a bracketed note, or a `·` / dash note. A colon (`:` / `：`) starts a subtitle, not a
# note, so `## ▶ 轮次台账：导入接口` is an ordinary section; only `## 追记：<topic>` (a dated postscript form) keeps it.
# A bracketed note followed by a colon subtitle (`## ▶ 轮次台账（可选）：导入接口`) is handled by the subtitle branch.
TRAILING_NOTE_RE = re.compile(r"\s*(?:[\(\（\[\【·—–]|\s-\s).*$")
COLON_NOTE_RE = re.compile(r"\s*[:：].*$")
COLON_NOTE_TITLES = {"追记", "postscript"}
BRACKET_TAIL_RE = re.compile(r"\s*[\(\（\[\【][^()\[\]（）【】]*[\)\）\]\】]\s*$")
OPENERS, CLOSERS = "(（[【", ")）]】"


def split_subtitle(t):
    """Split at the first colon outside brackets: (head, True) when one exists, else (t, False)."""
    depth = 0
    for i, ch in enumerate(t):
        if ch in OPENERS:
            depth += 1
        elif ch in CLOSERS:
            depth = max(depth - 1, 0)
        elif ch in ":：" and depth == 0:
            return t[:i].strip(), True
    return t, False
# Slice records (`## S1 接口 · 记录`, `## Slice S2 record`, `## S1—S3 记录`, `## 切片记录`): a slice token plus a record word.
SLICE_TOKEN_RE = re.compile(r"(?:^|[\s·])(?:S\d+[a-z]?(?:\s*[–—~～-]\s*S?\d+[a-z]?)?|切片|slices?)(?=$|[\s·:：(（])", re.I)
GLUED_SLICE_RECORD_RE = re.compile(r"^(?:切片|slices?)\s*(?:记录|汇报|收口|records?|reports?)$", re.I)
RECORD_WORD_RE = re.compile(r"记录|汇报|收口|\brecords?\b|\breports?\b", re.I)


def heading_title(line):
    """Normalize an H2 heading (`## ...`) to its bare control title without leading marker or trailing note."""
    t = line[3:].strip() if line.startswith("## ") else line.strip()
    t = LEADING_MARKER_RE.sub("", t).strip()
    head, subtitle = split_subtitle(t)
    if subtitle:
        # A colon subtitle keeps the heading ordinary, unless the head (minus a bracketed note) is a postscript.
        head = BRACKET_TAIL_RE.sub("", head).strip()
        return head if head.lower() in COLON_NOTE_TITLES else t
    return TRAILING_NOTE_RE.sub("", t).strip()


def is_slice_record_heading(line):
    """Restricted slice-record heading: names a slice (S<n> / 切片 / slice) and a record word."""
    t = line[3:].strip() if line.startswith("## ") else line.strip()
    t = LEADING_MARKER_RE.sub("", t).strip()
    return bool(GLUED_SLICE_RECORD_RE.match(t) or (SLICE_TOKEN_RE.search(t) and RECORD_WORD_RE.search(t)))


def is_exempt_heading(line):
    title = heading_title(line)
    return title in EXEMPT_TITLES or title.lower() in EXEMPT_TITLES or is_slice_record_heading(line)


def is_plan_heading(line):
    title = heading_title(line)
    return title in PLAN_TITLES or title.lower() in PLAN_TITLES
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
GIT_TIMEOUT = 30


class Usage(Exception):
    pass


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as fh:  # -sig: drop a BOM
        return fh.read()


def split_lines(text):
    """Lines as awk / grep see them: split on \\n, no empty tail for a final newline."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def chomp_cr(line):
    return line[:-1] if line.endswith("\r") else line


def parse_table(text):
    """Header-driven parse (Chinese or English column names) → (has_category, [(id, {field: value})])."""
    has_cat, rows, cols, in_table = True, [], {}, False
    for raw in split_lines(text):
        line = chomp_cr(raw)
        if not line.startswith("|"):
            continue
        cells = [c.strip(" \t").replace("\x01", "|") for c in line.replace("\\|", "\x01").split("|")]
        if len(cells) > 1 and cells[1] == "ID":
            cols = {}
            for i in range(1, len(cells) - 1):
                key = HEADER_KEYS.get(cells[i], "")
                if key:
                    cols[key] = i
            in_table, has_cat = True, "cat" in cols
            continue
        if in_table and len(cells) > 1 and re.fullmatch(r"T[0-9]+", cells[1]):
            rows.append((cells[1], {f: (cells[cols[f]] if f in cols and cols[f] < len(cells) else "") for f in FIELDS}))
    return has_cat, rows


def section(text, heading_re):
    """Lines under a heading matching heading_re until the next heading."""
    out, on = [], False
    for raw in split_lines(text):
        line = chomp_cr(raw)
        if re.match(r"#+ ", line):
            on = bool(re.search(heading_re, line))
            continue
        if on:
            out.append(line)
    return out


TERMS_HEADING = re.compile(r"Terms|术语与口径|术语与定义|术语表", re.I)


def norm_cell(s):
    """Compare cells by content, not by markdown dressing."""
    return re.sub(r"\s+", " ", re.sub(r"[`*]", "", s or "")).strip()


def diff_hint(a, b, span=12):
    """A short window around the first differing character (or the common tail)."""
    limit = min(len(a), len(b))
    i = next((k for k in range(limit) if a[k] != b[k]), limit)
    lo = max(0, i - span)
    return "%s⟪%s⟫%s / %s⟪%s⟫%s" % (
        a[lo:i], a[i:i + 1] or "∅", a[i + 1:i + 1 + span],
        b[lo:i], b[i:i + 1] or "∅", b[i + 1:i + 1 + span])


def table_fields(lines):
    """Canonical fields present in a spec Terms table header (name/def/method/thr/...)."""
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [c.strip(" \t") for c in line.replace("\\|", "\x01").split("|")]
        if "ID" in cells:
            return {HEADER_KEYS.get(c, "") for c in cells if HEADER_KEYS.get(c)}
    return set()


def terms_levels(content):
    """(start, level, end) of the Terms section in fence-stripped lines; end is same-or-higher heading."""
    start, level = -1, 0
    for index, line in enumerate(content):
        m = re.match(r"(#+)\s", line)
        if not m:
            continue
        if start < 0:
            if TERMS_HEADING.search(line):
                start, level = index, len(m.group(1))
        elif len(m.group(1)) <= level:
            return start, level, index
    return (start, level, len(content)) if start >= 0 else (-1, 0, -1)


def terms_section(text):
    """The Terms section body, fenced blocks blanked and sub-headings kept."""
    content, _ = strip_fences(text)
    start, _, end = terms_levels(content)
    return content[start + 1:end] if start >= 0 else []


def outside_terms(text):
    """Lines outside the Terms section (fenced blocks blanked); sub-headings stay inside."""
    content, _ = strip_fences(text)
    start, level, end = terms_levels(content)
    if start < 0:
        return content
    return content[:start] + content[end:]


def ids_outside_terms(text):
    """Term IDs cited outside the spec's Terms section."""
    out = set()
    for line in outside_terms(text):
        out.update(ID_RE.findall(line))
    return out


def cfg(text, keys):
    pat = re.compile(r"^>? ?(%s)[:：]" % keys)
    for line in split_lines(text.replace("\r", "")):
        m = pat.match(line)
        if m:
            return line[m.end():].strip()
    return ""


def strip_fences(text):
    """Same line count, CR removed, lines inside ``` / ~~~ fences blanked; second value False if a fence never closes."""
    out, fence = [], ""
    for raw in split_lines(text):
        line = chomp_cr(raw)
        if not fence:
            m = FENCE_OPEN.match(line)
            if m:
                run = m.group(1)
                if run[0] == "`" and "`" in line[m.end():]:
                    out.append(line)  # inline code, not a fence
                    continue
                fence = run
                out.append("")
                continue
            out.append(line)
            continue
        t = re.sub(r"^ {0,3}", "", line, count=1).rstrip(" \t")
        if t[:1] == fence[0] and re.fullmatch(r"`+|~+", t) and len(t) >= len(fence):
            fence = ""
        out.append("")
    return out, fence == ""


def as_text(data):
    """The file as text, or None when it is binary (holds a NUL or is not valid UTF-8)."""
    if data is None or b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def walk_files(root):
    """Files under root in directory order (like grep -r): no symlinks, skip .git / node_modules."""
    try:
        with os.scandir(root) as it:
            entries = list(it)
    except OSError:
        return
    for entry in entries:
        try:
            if entry.is_symlink():
                continue
            if entry.is_dir():
                if entry.name in (".git", "node_modules"):
                    continue
                yield from walk_files(entry.path)
            elif entry.is_file():
                yield entry.path
        except OSError:
            continue


def grep_lines(paths, match):
    """grep -rIn: yield (prefix, line) for matching lines; prefix is 'path:' when several files may be searched."""
    named = len(paths) > 1 or any(os.path.isdir(p) for p in paths)
    for p in paths:
        files = walk_files(p) if os.path.isdir(p) else ([p] if os.path.isfile(p) else [])
        for f in files:
            try:
                with open(f, "rb") as fh:
                    head = fh.read(8192)  # a NUL up front = binary: skip without reading the rest
                    data = None if b"\0" in head else head + fh.read()
            except OSError:
                continue
            text = as_text(data)
            if text is None:
                continue
            for n, raw in enumerate(split_lines(text), 1):
                line = chomp_cr(raw)
                if match(line):
                    yield ("%s:" % f if named else ""), "%d:%s" % (n, line)


def cut_chars(s, n):
    """First n characters (like a multibyte-aware `cut -c1-n`)."""
    return s[:n]


def git(args, cwd):
    try:
        proc = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.decode("utf-8", "replace") if proc.returncode == 0 else None


def word_re(term_id):
    return re.compile(r"\b%s\b" % re.escape(term_id))


class Gate:
    def __init__(self, table_path, specs, spec_dir, codes, base, base_set, summary=False):
        self.table_path, self.specs, self.codes, self.base, self.base_set = table_path, specs, codes, base, base_set
        self.summary = summary
        self.text = read_text(table_path)
        self.has_cat, rows = parse_table(self.text)
        self.ids = [i for i, _ in rows]
        self.row = {}
        for i, r in rows:
            self.row[i] = r
        dir_specs = []
        if spec_dir and os.path.isdir(spec_dir):
            with os.scandir(spec_dir) as it:
                dir_specs = sorted(e.path for e in it
                                   if e.is_file(follow_symlinks=False) and re.fullmatch(r"spec-.*\.md", e.name))
        self.all_specs, seen = [], set()
        for f in specs + dir_specs:
            k = os.path.realpath(f)
            if k not in seen:
                seen.add(k)
                self.all_specs.append(f)
        self.fails, self.warns, self.fail_items = [], [], []
        self.align = []

    # -- row helpers
    def get(self, term_id, field):
        return self.row.get(term_id, {}).get(field, "")

    def known(self, term_id):
        return self.get(term_id, "name") != ""

    def retired(self, term_id):
        s = self.get(term_id, "status")
        return "retired" in s or "作废" in s

    def reconfirm(self, term_id):
        s = self.get(term_id, "status")
        return "待复核" in s or "reconfirm" in s or "needs-review" in s

    def parents(self, term_id):
        return re.findall(r"T[0-9]+", self.get(term_id, "par"))

    def descendants(self, term_id):
        seen, queue, out = set(), [term_id], []
        while queue:
            cur = queue.pop(0)
            for i in self.ids:
                for p in self.parents(i):
                    if p == cur and i not in seen:
                        seen.add(i)
                        queue.append(i)
                        out.append(i)
        return out

    def has_term_ref(self, text):
        for i in self.ids:
            if not self.retired(i) and self.known(i) and self.get(i, "name") in text:
                return True
        return any(self.known(i) and not self.retired(i) for i in ID_RE.findall(text))

    # -- findings
    def fail(self, item, msg):
        self.fails.append("[FAIL #%s] %s" % (item, msg))
        self.fail_items.append(item)

    def warn(self, item, msg):
        self.warns.append("[WARN #%s] %s" % (item, msg))

    def gene(self, item, msg):
        """Items 9–15 are warnings in the grace period."""
        if self.mode == "宽限":
            self.warn(item, "(宽限) " + msg)
        else:
            self.fail(item, msg)

    def configure(self):
        raw = cfg(self.text, "基因闸门|Genome gate") or "hard"
        self.mode_odd = ""
        if raw in ("宽限", "grace", "Grace", "GRACE"):
            self.mode = "宽限"
        elif raw in ("硬", "hard", "Hard", "HARD"):
            self.mode = "硬"
        else:
            self.mode, self.mode_odd = "硬", raw
        self.cap_root_s = re.sub(r"[^0-9]", "", cfg(self.text, "根词上限|Root cap") or "12") or "12"
        self.cap_name_s = re.sub(r"[^0-9]", "", cfg(self.text, "名称上限|Name cap") or "8") or "8"
        self.cap_root, self.cap_name = int(self.cap_root_s), int(self.cap_name_s)

    def impact(self, term_id):
        if not self.known(term_id):
            raise Usage("no such term: %s" % term_id)
        name = lambda t: self.get(t, "name")
        print("影响清单: %s「%s」(%s, %s)" % (term_id, name(term_id), self.get(term_id, "cat"), self.get(term_id, "kind")))
        desc = self.descendants(term_id)
        if not desc:
            print("子孙词: 无")
        else:
            print("子孙词 (改了 %s 后须逐个复核, 状态先标「待复核」):" % term_id)
            for d in desc:
                print("  %s「%s」 父词: %s" % (d, name(d), self.get(d, "par")))
        print("引用位置 (spec · 代码 · 测试 · 图, 逐项勾「已改」或「仍成立 + 理由」):")

        def hits(paths, match):
            out = []
            for prefix, line in grep_lines(paths, match):
                out.append(cut_chars(prefix + line, 130))
                if len(out) >= 12:
                    break
            return out

        for t in [term_id] + desc:
            print(" -- %s「%s」" % (t, name(t)))
            if self.all_specs:
                rx, nm = word_re(t), name(t)
                for h in sorted(set(hits(self.all_specs, rx.search) + hits(self.all_specs, lambda s: nm in s))):
                    print("    " + h)
            if self.codes:
                rx = word_re(t)
                for h in hits(self.codes, rx.search):
                    print("    " + h)

    def check(self):
        if self.mode_odd:
            self.warn("cfg", "基因闸门取值「%s」无法识别, 按硬模式处理" % self.mode_odd)
        name = lambda t: self.get(t, "name")
        # #3 confirmed row without a source (always hard)
        for i in self.ids:
            if self.get(i, "status").startswith("confirmed") and not self.get(i, "src"):
                self.fail(3, "%s「%s」状态 confirmed 但来源为空" % (i, name(i)))
        # #9 genealogy + #10 roots + #15 theory basis
        roots = 0
        for i in self.ids:
            if self.retired(i):
                continue
            cat = self.get(i, "cat")
            if cat not in CATEGORIES:
                self.gene(9, "%s「%s」类别「%s」不在 需求/架构/算法/理论/逻辑/约束 (need/architecture/algorithm/theory/logic/constraint) 之内" % (i, name(i), cat))
            ps, kind = self.parents(i), self.get(i, "kind")
            if kind in ("根", "root", "Root"):
                roots += 1
                if ps:
                    self.gene(9, "%s 是根词却写了父词: %s" % (i, self.get(i, "par")))
                if not self.get(i, "status").startswith("confirmed"):
                    self.gene(10, "根词 %s「%s」未经用户确认 (状态: %s)" % (i, name(i), self.get(i, "status")))
            elif kind in ("长", "grown", "Grown"):
                if not ps:
                    self.gene(9, "%s 是长出来的词, 但没有父词" % i)
                for p in ps:
                    if not self.known(p):
                        self.gene(9, "%s 的父词 %s 不存在" % (i, p))
                    elif self.retired(p):
                        self.gene(9, "%s 的父词 %s 已作废" % (i, p))
            else:
                self.gene(9, "%s「根/长」列必须是 根/root 或 长/grown (现为「%s」)" % (i, kind))
            if i in self.descendants(i):
                self.gene(9, "%s 的家谱成环" % i)
            if cat in ("理论", "theory", "Theory"):
                src = self.get(i, "src")
                if not src or not re.search(r"论文|协议|标准|RFC|文档|实测|测量|源码|代码|\.md|\.go|http|doi", src):
                    self.gene(15, "理论词 %s「%s」要写外部依据 (论文 / 协议文档 / 实测 / 源码), 来源列现为「%s」" % (i, name(i), src))
        self.roots = roots
        if roots > self.cap_root:
            self.gene(10, "根词 %d 个, 超过上限 %d" % (roots, self.cap_root))
        self.check_names()
        self.check_propagation()
        for i in self.ids:
            if self.reconfirm(i):
                self.warn(13, "%s「%s」待复核 / reconfirm (进入施工前须清零)" % (i, name(i)))
        self.check_specs()
        self.check_code()
        cand = section(self.text, "候选|Candidates")
        open_n = sum(1 for l in cand if l.startswith("|") and len(l.split("|")) > 4 and re.search("待问|pending", l.split("|")[4]))
        if open_n:
            self.warn(10, "候选表里有 %d 条「待问」/pending, 入口时要逐条问用户" % open_n)
        if self.all_specs:
            texts = []
            for s in self.all_specs:
                try:
                    texts.append(split_lines(read_text(s)))
                except OSError:
                    pass
            for i in self.ids:
                if self.retired(i):
                    continue
                rx, nm = word_re(i), name(i)
                if not any(rx.search(l) or nm in l for t in texts for l in t):
                    self.warn(11, "%s「%s」没有任何 spec 引用 (悬空)" % (i, nm))

    def check_names(self):
        """#12 plain names: length, ASCII, several names in one cell, deny list, duplicates, collisions with former names."""
        proper = " "
        for l in section(self.text, "专有名词|Proper names|Proper nouns"):
            if not l.startswith("|"):
                continue
            parts = l.split("|")
            n = parts[1].strip(" \t") if len(parts) > 1 else ""
            if n and not n.startswith(("名称", "Name", "---", ":--")):
                proper += n + " "
        deny_path = os.path.join(os.path.dirname(self.table_path), "jargon-deny.txt")
        deny = []
        if os.path.isfile(deny_path):
            raw = read_text(deny_path).split("\n")
            deny = [chomp_cr(x) for x in raw[:-1]]  # a last line without a newline is not read; CRLF ok
        for i in self.ids:
            if self.retired(i):
                continue
            n = self.get(i, "name")
            if len(n) > self.cap_name:
                self.gene(12, "%s「%s」名称 %d 字, 超过上限 %d" % (i, n, len(n), self.cap_name))
            if re.search(r"[A-Za-z0-9_]", n) and (" %s " % n) not in proper:
                self.gene(12, "%s「%s」含英文 / 数字 / 下划线, 不是大白话 (确属项目专有名词的, 登记进「专有名词」表)" % (i, n))
            if any(c in n for c in ("/", "、", "／", " ", ",", "，")):
                self.gene(12, "%s「%s」一行写了不止一个名字 (一行一个概念、一个名字)" % (i, n))
            for bad in deny:
                if bad and bad in n:
                    self.gene(12, "%s「%s」含黑话词「%s」(jargon-deny.txt)" % (i, n, bad))
            for o in self.ids:
                if o == i or self.retired(o):
                    continue
                if self.get(o, "name") == n:
                    self.gene(12, "%s 与 %s 重名「%s」" % (i, o, n))
                for a in re.split("[；;]", self.get(o, "alias")):
                    a = a.strip(" \t")
                    if a and a == n:
                        self.gene(12, "%s「%s」与 %s 的旧称相同, 一个名字不能指两件事" % (i, n, o))

    def check_propagation(self):
        """#13 a term whose definition / method / threshold changed vs the base → descendants must be 待复核.
        Symlinks are resolved first: a linked table or directory compares the real file."""
        absolute = os.path.realpath(self.table_path)
        top = git(["rev-parse", "--show-toplevel"], os.path.dirname(absolute))
        top = top.strip() if top else ""
        if not top:
            if self.base_set:
                self.warn(13, "这张表不在 git 仓库里, --base %s 没有生效" % self.base)
            return
        rel = os.path.relpath(absolute, os.path.realpath(top)).replace(os.sep, "/")
        if git(["rev-parse", "-q", "--verify", self.base + "^{commit}"], top) is None:
            if self.base_set:
                raise Usage("unknown --base revision: %s" % self.base)
            self.warn(13, "仓库里还没有 %s 这个版本, 本次未做传播比对" % self.base)
            return
        if git(["cat-file", "-e", "%s:%s" % (self.base, rel)], top) is None:
            self.warn(13, "%s 里还没有这张表 (%s), 本次未做传播比对" % (self.base, rel))
            return
        old = {}
        for i, r in parse_table(git(["show", "%s:%s" % (self.base, rel)], top) or "")[1]:
            old[i] = r
        for i in self.ids:
            if i not in old:
                continue
            o = old[i]
            if any(o[f] != self.get(i, f) for f in ("def", "method", "thr")):
                for d in self.descendants(i):
                    if self.retired(d):
                        continue
                    own_change = d in old and old[d]["def"] != self.get(d, "def")
                    if not (self.reconfirm(d) or own_change):
                        self.gene(13, "%s 的定义 / 判法 / 阈值相对 %s 改了, 子孙词 %s「%s」还没标「待复核」/reconfirm" % (i, self.base, d, self.get(d, "name")))

    def check_specs(self):
        """#11 orphans in specs + spec-cited IDs (#14 retired) + entry-scan state."""
        scanned = [l for l in section(self.text, "已扫描|Scanned") if l.startswith("- ")]
        for s in self.all_specs:
            if not os.path.isfile(s):
                continue
            bn = os.path.basename(s)
            if not any(bn in l for l in scanned):
                self.warn(11, "入口扫描还没处理这份 spec: %s (见 spec-control Stage 0d)" % bn)
        for s in self.specs:
            if not os.path.isfile(s):
                self.warn(4, "%s does not exist; alignment not checked" % s)
                self.align.append((os.path.basename(s), "MISSING", 0))
                continue
            bn = os.path.basename(s)
            raw = read_text(s)
            content, closed = strip_fences(raw)
            if not closed:
                self.gene(11, "%s 有没闭合的代码围栏 (``` 或 ~~~), 之后的内容都没检查" % bn)
            orphan = 0
            h2_indices = [idx for idx, l in enumerate(content) if l.startswith("## ")]
            for pos, idx in enumerate(h2_indices):
                h = content[idx]
                if is_exempt_heading(h):
                    continue
                end = h2_indices[pos + 1] if pos + 1 < len(h2_indices) else len(content)
                body = content[idx + 1:end]
                bline = next((l for l in body if re.match(r"(\*\*)?(依据|Basis)(\*\*)?[:：]", l)), "")
                if not bline or not self.has_term_ref(bline):
                    orphan += 1
                    if orphan <= 3:
                        self.gene(11, "%s 章节「%s」没有「依据：」加术语名或编号的行" % (bn, h[3:]))
            if orphan > 3:
                self.gene(11, "%s 另有 %d 个章节没有「依据：」加术语名或编号的行 (共 %d 个)" % (bn, orphan - 3, orphan))
            # plan table (scoped strictly to the Development plan section)
            for pos, idx in enumerate(h2_indices):
                if not is_plan_heading(content[idx]):
                    continue
                end = h2_indices[pos + 1] if pos + 1 < len(h2_indices) else len(content)
                plan_body = content[idx + 1:end]
                heads = [n for n, l in enumerate(plan_body) if re.match(r"\|.*(功能模块|Feature module)", l)]
                for hl in heads:  # every plan table in the section, not only the first
                    header = plan_body[hl]
                    if not re.search("依据术语|依据|Basis terms|Terms cited|Basis", header):
                        self.gene(11, "%s 开发计划表没有「依据术语」/Basis terms 列" % bn)
                    else:
                        hs = header.split("|")
                        ix = max((k for k, c in enumerate(hs) if re.search("依据|Basis|Terms cited", c)), default=-1)
                        miss = 0
                        for prow in plan_body[hl + 2:]:
                            if not prow.startswith("|"):
                                break
                            cells = prow.split("|")
                            cell = cells[ix] if 0 <= ix < len(cells) else ""
                            if not self.has_term_ref(cell):
                                miss += 1
                        if miss:
                            self.gene(11, "%s 开发计划表有 %d 行没写依据术语 (请写术语名或编号)" % (bn, miss))
            # IDs in the spec must point at live rows (IDs themselves are fine: the spec is agent-to-agent)
            for n, line in enumerate(content, 1):
                if not ID_RE.search(line) or re.match(r"\| *T[0-9]+ *\|", line):
                    continue
                for i in sorted(set(ID_RE.findall(line))):
                    if not self.known(i):
                        self.warn(14, "%s:%d 引用了表里没有的 %s" % (bn, n, i))
                    elif self.retired(i):
                        self.gene(14, "%s:%d 引用了已作废的 %s「%s」" % (bn, n, i, self.get(i, "name")))
            self.check_alignment(s, raw)

    def check_alignment(self, path, text):
        """#4: the spec's embedded Terms table matches the genome on name/definition/method/threshold.

        Source and Status stay informational (a spec may carry its own status), so they are not compared."""
        bn = os.path.basename(path)
        lines = terms_section(text)
        body = "\n".join(outside_terms(text))
        if not lines:
            mentioned = ID_RE.findall(body)
            if mentioned or self.has_term_ref(body):
                self.fail(4, "%s has no Terms section but cites a term" % bn)
                self.align.append((bn, "MISSING-TERMS", len(mentioned) or 1))
            else:
                self.align.append((bn, "OK", 0))
            return
        _, rows = parse_table("\n".join(lines))
        if not rows:
            if self.ids and (ID_RE.search(body) or self.has_term_ref(body)):
                self.fail(4, "%s Terms table is unparsable (no ID column or empty)" % bn)
                self.align.append((bn, "UNPARSABLE", 1))
            else:
                self.align.append((bn, "OK", 0))
            return
        present, embedded, drift = table_fields(lines), {}, 0
        for tid, r in rows:
            if not self.known(tid):
                self.fail(14, "%s: %s in the Terms table is not in the genome" % (bn, tid))
                drift += 1
                continue
            if self.retired(tid):
                self.fail(14, "%s: the Terms table cites retired %s「%s」" % (bn, tid, self.get(tid, "name")))
                drift += 1
                continue
            embedded[tid] = r
            for field, label in (("name", "名称"), ("def", "定义"), ("method", "判法"), ("thr", "阈值")):
                if field not in present:
                    if field in ("name", "def"):
                        self.fail(4, "%s Terms table lacks the %s column" % (bn, label))
                        drift += 1
                    continue
                sv, gv = norm_cell(r.get(field, "")), norm_cell(self.get(tid, field))
                if gv and not sv:
                    self.fail(4, "%s %s「%s」 not copied (the genome has a value)" % (bn, tid, label))
                    drift += 1
                elif sv and not gv:
                    self.fail(4, "%s %s「%s」 is empty in the genome but filled in the spec" % (bn, tid, label))
                    drift += 1
                elif sv != gv:
                    self.fail(4, "%s %s「%s」 differs from the genome: %s" % (bn, tid, label, diff_hint(sv, gv)))
                    drift += 1
        cited_ids = ids_outside_terms(text)
        embedded_names = [norm_cell(r.get("name", "")) for r in embedded.values()]

        def cited_by_name(tid):
            name = norm_cell(self.get(tid, "name"))
            if not name or name not in body:
                return False
            # A parent name is a substring of a longer, already-copied child name (四象 ⊂ 开盘四象).
            return not any(other and other != name and name in other for other in embedded_names)

        missing = [t for t in self.ids
                   if t not in embedded and not self.retired(t)
                   and (t in cited_ids or cited_by_name(t))]
        if missing:
            self.fail(4, "%s cites outside the Terms table but does not copy: %s" % (bn, ", ".join(missing[:5])))
            drift += len(missing)
        if drift:
            self.align.append((bn, "DRIFT", drift))
        else:
            self.align.append((bn, "OK", len(rows)))

    def check_code(self):
        """#14 code pointers: every `see Txx` names a live row."""
        see = re.compile(r"see T[0-9]{2,}")
        for root in self.codes:
            if not os.path.isdir(root):
                continue
            count = 0
            for prefix, line in grep_lines([root], see.search):
                full = cut_chars(prefix + line, 200)
                count += 1
                if count > 3000:
                    break
                path = prefix[:-1]  # "path:" — never split on ":" (Windows drive letters)
                for m in see.findall(full):
                    i = m[4:]
                    if not self.known(i):
                        self.gene(14, "代码里 see %s 指向表里没有的行: %s" % (i, path))
                    elif self.retired(i):
                        self.gene(14, "代码里 see %s 指向已作废的行「%s」: %s" % (i, self.get(i, "name"), path))

    def report(self):
        if not self.summary:
            print("term-gate 检查: %s (模式: %s · 根词上限 %s · 名称上限 %s · %d 行 · 根词 %d)"
                  % (self.table_path, self.mode, self.cap_root_s, self.cap_name_s, len(self.ids), self.roots))
            for w in self.warns:
                print("  " + w)
            for f in self.fails:
                print("  " + f)
        for bn, state, n in self.align:
            if state == "OK":
                print("Genome alignment: %s OK (%d rows)" % (bn, n))
            else:
                print("Genome alignment: %s %s (%d)" % (bn, state, n))
        if self.fails:
            items = ",".join(str(n) for n in sorted(set(int(x) for x in self.fail_items)))
            print("term-gate: FAIL #%s — %s" % (items, self.fails[0].split("] ", 1)[1]))
            return 1
        print("term-gate: PASS (%d rows, %d warns)" % (len(self.ids), len(self.warns)))
        return 0


def resolve_skill_roots(workspace, explicit):
    """Skill roots: --skills-root > NEURON_LOOPER_SKILLS_ROOTS > workspace + common agent roots."""
    roots = list(explicit or [])
    env = os.environ.get("NEURON_LOOPER_SKILLS_ROOTS", "")
    roots += [p for p in env.split(os.pathsep) if p]
    if not roots:
        ws = os.path.abspath(os.path.expanduser(workspace))
        home = os.path.expanduser("~")
        roots = [os.path.join(ws, ".vscode", "skills"), os.path.join(ws, ".agents", "skills"),
                 os.path.join(home, ".agents", "skills"), os.path.join(home, ".codex", "skills"),
                 os.path.join(home, ".gemini", "skills")]
    return [os.path.expanduser(root) for root in roots]


def resolve_workspace(workspace, prefix, skills_roots=None):
    """Resolve the required genome and the working spec for --workspace."""
    ws = os.path.abspath(os.path.expanduser(workspace))
    docs = os.path.join(ws, ".vscode", "docs")
    p = (prefix or "").strip().strip("\"'`")
    if not p:
        try:
            with open(os.path.join(docs, ".active-prefix"), encoding="utf-8-sig") as fh:
                p = next((l.strip().strip("\"'`") for l in fh if l.strip()), "")
        except OSError:
            p = ""
    if not p:
        raise Usage("--workspace needs --prefix or %s" % os.path.join(docs, ".active-prefix"))
    roots = resolve_skill_roots(ws, skills_roots)
    table = ""
    for root in roots:
        for name in (p + ".genome.md", "terms.md"):
            cand = os.path.join(root, p + "-looper-milestone", "references", name)
            if os.path.isfile(cand):
                table = cand
                break
        if table:
            break
    if not table:
        raise Usage("genome not found for prefix %s (looked under %s)" % (p, ", ".join(roots)))
    spec = ""
    try:
        with open(os.path.join(docs, p, ".active-spec"), encoding="utf-8-sig") as fh:
            line = next((l.strip().strip("\"'`") for l in fh if l.strip()), "")
        for cand in (os.path.join(ws, line), os.path.join(docs, p, line)):
            if line and os.path.isfile(cand):
                spec = cand
                break
    except OSError:
        pass
    return table, spec


def parse_args(argv):
    table, specs, spec_dir, codes, base, base_set, impact = "", [], "", [], "HEAD", False, ""
    workspace, prefix, summary, skills_roots = "", "", False, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--spec", "--spec-dir", "--code-root", "--base", "--impact", "--workspace", "--prefix", "--skills-root"):
            if i + 1 >= len(argv) or argv[i + 1] == "":
                raise Usage("missing value for %s" % a)
            v = argv[i + 1]
            i += 2
            if a == "--spec":
                specs.append(v)
            elif a == "--spec-dir":
                spec_dir = v
            elif a == "--code-root":
                codes.append(v)
            elif a == "--base":
                base, base_set = v, True
            elif a == "--workspace":
                workspace = v
            elif a == "--prefix":
                prefix = v
            elif a == "--skills-root":
                skills_roots.append(v)
            else:
                impact = v
            continue
        if a == "--summary":
            summary = True
            i += 1
            continue
        if a in ("-h", "--help"):
            print(__doc__.strip())
            sys.exit(0)
        if a.startswith("-"):
            raise Usage("unknown option: %s" % a)
        table = a
        i += 1
    return table, specs, spec_dir, codes, base, base_set, impact, workspace, prefix, summary, skills_roots


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        table, specs, spec_dir, codes, base, base_set, impact, workspace, prefix, summary, skills_roots = parse_args(argv)
        if workspace:
            try:
                auto_table, auto_spec = resolve_workspace(workspace, prefix, skills_roots)
            except Usage as exc:
                if not table:
                    raise
                auto_table, auto_spec = "", ""
                print("Genome alignment: N/A (%s)" % exc)
            table = table or auto_table
            if auto_spec and not specs:
                specs.append(auto_spec)
        if not table or not os.path.isfile(table):
            raise Usage("usage: term-gate.py <prefix.genome.md|terms.md> [options] | --workspace DIR [--prefix P]")
        gate = Gate(table, specs, spec_dir, codes, base, base_set, summary)
        if workspace and not specs:
            print("Genome alignment: N/A (no active spec resolved)")
        if not gate.has_cat:
            print("term-gate: SKIP (%d rows; 表头无「类别」列 = 旧格式, 未做基因组升级)" % len(gate.ids))
            return 0
        gate.configure()
        if impact:
            gate.impact(impact)
            return 0
        gate.check()
        return gate.report()
    except Usage as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
