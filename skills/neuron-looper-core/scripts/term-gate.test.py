#!/usr/bin/env python3
"""term-gate.test.py — regression cases for term-gate.py (Python 3.8+ stdlib, any OS).

Run: python3 term-gate.test.py   (exit 0 = all cases pass). Fixtures live in a temp directory only.
Linux verified; Windows and macOS are unverified in this batch (see the milestone spec).
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "term-gate.py")
HAS_GIT = shutil.which("git") is not None

ZH_GENOME = """基因闸门: 宽限
根词上限: 12
名称上限: 8

## 词表

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | 类别 | 根/长 | 父词 | 旧称 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时后失败且不重试。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | 做法 | n/a | confirmed | 约束 | 根 |  |  |

## 候选与不收

| 候选名 | 一句话来由 | 出处 | 状态 | 记录 |
|---|---|---|---|---|

## 已扫描的 spec

- spec-zh.md @ 2026-01-01

## 专有名词

| 名称 | 指什么 |
|---|---|
"""

ZH_SPEC = """## ▶ 状态头

- 状态: 施工中

## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时后失败且不重试。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | confirmed |

## 做法

依据：请求时限

按请求时限失败。

## 开发计划

| 功能模块 | 依据术语 |
|---|---|
| 截止 | 请求时限 |
"""


def en_genome(mode="grace", status="confirmed", scanned="spec-en.md", candidate=""):
    return """Genome gate: {mode}
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | Approach | n/a | {status} | constraint | root |  |  |

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|
{candidate}
## Scanned specs

- {scanned} @ 2026-01-01

## Proper nouns

| Name | What it refers to |
|---|---|
| Deadline | wall-clock limit for a request |
""".format(mode=mode, status=status, scanned=scanned, candidate=candidate)


EN_SPEC = """## ▶ State head

- Status: construction

## Terms & definitions

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | confirmed |

## Approach

Basis: Deadline

Honor the request deadline.

## Development plan

| Feature module | Basis terms |
|---|---|
| cutoff | Deadline |
"""

CFG_ROWS = ("| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n"
            "| T01 | 请求时限 | 超时失败。 | 计时 | 按 RPC | user:test | confirmed | 约束 | 乱 |  |\n")


class TermGate(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, rel, text, newline="\n"):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline=newline) as fh:
            fh.write(text)
        return path

    def gate(self, *args, env=None):
        merged = dict(os.environ, **(env or {}))
        proc = subprocess.run([sys.executable, GATE] + list(args), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=60, env=merged)
        return proc.returncode, proc.stdout.decode("utf-8", "replace")

    def expect(self, args, rc, *contains, absent=(), env=None):
        code, out = self.gate(*args, env=env)
        self.assertEqual(code, rc, out)
        for text in contains:
            self.assertIn(text, out)
        for text in absent:
            self.assertNotIn(text, out)
        return out

    def en(self, spec_name="spec-en.md", spec=EN_SPEC, **genome):
        genome.setdefault("scanned", spec_name)
        return self.write("en/demo.genome.md", en_genome(**genome)), self.write("en/" + spec_name, spec)

    # --- language: Chinese and English headings
    def test_chinese_genome_and_spec_pass(self):
        g, s = self.write("zh/demo.genome.md", ZH_GENOME), self.write("zh/spec-zh.md", ZH_SPEC)
        self.expect([g, "--spec", s, "--spec-dir", os.path.dirname(s)], 0, "term-gate: PASS (1 rows, 0 warns)")

    def test_english_genome_and_spec_pass(self):
        g, s = self.en()
        self.expect([g, "--spec", s, "--spec-dir", os.path.dirname(s)], 0, "term-gate: PASS (1 rows, 0 warns)")

    def test_english_pending_candidate_warns(self):
        g, s = self.en(candidate="| spare idea | example | chat | pending |  |\n")
        self.expect([g, "--spec", s, "--spec-dir", os.path.dirname(s)], 0, "pending", "1 warns")

    def test_english_reconfirm_warns(self):
        g, s = self.en(status="reconfirm")
        self.expect([g, "--spec", s, "--spec-dir", os.path.dirname(s)], 0, "reconfirm")

    def test_missing_basis_line_fails_11(self):
        g, s = self.en("spec-bad.md", EN_SPEC.replace("Basis: Deadline\n\n", ""), mode="hard")
        self.expect([g, "--spec", s], 1, "term-gate: FAIL #11")

    # --- #13 propagation, also through symlinks
    @unittest.skipUnless(HAS_GIT, "git unavailable")
    def test_propagation_through_symlinks(self):
        real = self.write("repo/real/demo.genome.md", "基因闸门: 硬\n\n" + CFG_ROWS.replace("| 乱 |  |\n", "| 根 |  |\n")
                          + "| T02 | 重试次数 | 最多重试。 | 计数 | 3 | user:test | confirmed | 约束 | 长 | T01 |\n")
        repo = os.path.join(self.dir, "repo")
        paths = [real]
        try:
            os.makedirs(os.path.join(repo, "inst"))
            os.symlink(os.path.join("..", "real", "demo.genome.md"), os.path.join(repo, "inst", "demo.genome.md"))
            os.makedirs(os.path.join(self.dir, "outside"))
            os.symlink(os.path.join(repo, "real"), os.path.join(self.dir, "outside", "linked"))
            paths += [os.path.join(repo, "inst", "demo.genome.md"), os.path.join(self.dir, "outside", "linked", "demo.genome.md")]
        except (OSError, NotImplementedError):
            pass  # no symlink permission (e.g. Windows without developer mode): check the real path only
        for args in (["init", "-q"], ["-c", "user.email=t@t", "-c", "user.name=t", "add", "-A"],
                     ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"]):
            subprocess.run(["git", "-C", repo] + args, check=True, stdout=subprocess.DEVNULL)
        with open(real, encoding="utf-8") as fh:
            text = fh.read()
        self.write("repo/real/demo.genome.md", text.replace("超时失败。", "超时即失败。"))
        for p in paths:
            self.expect([p], 1, "[FAIL #13]")
        self.expect([real, "--base", "no-such-rev"], 2)

    # --- #2 gate mode survives trailing blanks and CRLF; an unknown value warns
    def test_grace_mode_with_trailing_space(self):
        self.expect([self.write("cfg/space.genome.md", "基因闸门: 宽限 \n\n" + CFG_ROWS)], 0)

    def test_grace_mode_with_crlf(self):
        self.expect([self.write("cfg/crlf.genome.md", "基因闸门: 宽限\n\n" + CFG_ROWS, newline="\r\n")], 0)

    def test_unknown_gate_value_falls_back_to_hard(self):
        self.expect([self.write("cfg/odd.genome.md", "基因闸门: 宽松\n\n" + CFG_ROWS)], 1, "无法识别")

    # --- #3 headings and plan tables inside code fences are not spec structure
    def test_fenced_heading_and_table_ignored(self):
        g = self.write("cfg/demo.genome.md", ZH_GENOME.replace("spec-zh.md @", "spec-fence.md @"))
        fenced = ZH_SPEC + "\n```bash\n## not a heading, a shell comment\n| 功能模块 | 别的列 |\n```\n\n````md\n```\n## still inside the outer fence\n````\n"
        s = self.write("cfg/spec-fence.md", fenced)
        self.expect([g, "--spec", s], 0, absent=("not a heading", "still inside"))
        self.write("cfg/spec-fence.md", fenced + "\n```\n## swallowed\n")
        self.expect([g, "--spec", s], 0, "没闭合的代码围栏")

    # --- the optional round ledger is a control section (exact title match, ZH/EN); same-prefix normal sections must still fail #11
    def test_round_ledger_section_is_exempt_zh_and_en(self):
        g_zh = self.write("rl/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rl.md @"))
        ledger_zh = "## ▶ 轮次台账（可选 · 仅多轮专项）\n| 专项 | 轮次 | 行类型 |\n|---|---|---|\n| c | R1 | 轮末 |\n\n"
        s_zh = self.write("rl/spec-rl.md", ZH_SPEC.replace("## 术语与口径", ledger_zh + "## 术语与口径"))
        self.expect([g_zh, "--spec", s_zh], 0, absent=("轮次台账",))

        g_en = self.write("rle/a.genome.md", en_genome(mode="hard", scanned="spec-rle.md"))
        ledger_en = "## ▶ Round ledger (optional)\n| Track | Round | Kind |\n|---|---|---|\n| c | R1 | round-end |\n\n"
        s_en = self.write("rle/spec-rle.md", EN_SPEC.replace("## Terms & definitions", ledger_en + "## Terms & definitions"))
        self.expect([g_en, "--spec", s_en], 0, absent=("Round ledger",))

    def test_heading_with_control_prefix_substring_is_not_exempt(self):
        g = self.write("rlp/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rlp.md @"))
        bad_sec = "\n## ▶ 轮次台账导入接口\n\n这里描述导入接口但没写依据行。\n"
        s = self.write("rlp/spec-rlp.md", ZH_SPEC + bad_sec)
        self.expect([g, "--spec", s], 1, "轮次台账导入接口", "没有「依据：」")

    def test_slice_record_heading_is_exempt_zh_and_en(self):
        g = self.write("sr/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-sr.md @"))
        recs = ("## S1 接口 · 记录\n- smoke✓@abc1234 → 3/3\n\n"
                "## S2 接口 · Record\n- smoke✓@abc1234 → 3/3\n\n"
                "## Slice S3 record\n- smoke✓@abc1234 → 3/3\n\n"
                "## 切片 S4 汇报\n- smoke✓@abc1234 → 3/3\n\n")
        s = self.write("sr/spec-sr.md", ZH_SPEC + "\n" + recs)
        self.expect([g, "--spec", s], 0, absent=("没有「依据：」",))

    def test_slice_heading_without_record_word_is_not_exempt(self):
        g = self.write("srn/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-srn.md @"))
        s = self.write("srn/spec-srn.md", ZH_SPEC + "\n## S1 接口设计\n\n这里描述接口设计但没写依据行。\n")
        self.expect([g, "--spec", s], 1, "S1 接口设计", "没有「依据：」")

    def test_colon_subtitle_on_control_title_is_not_exempt(self):
        g = self.write("rlc/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rlc.md @"))
        s = self.write("rlc/spec-rlc.md", ZH_SPEC + "\n## ▶ 轮次台账：导入接口\n\n这里描述导入接口但没写依据行。\n")
        self.expect([g, "--spec", s], 1, "轮次台账：导入接口", "没有「依据：」")

    def test_postscript_colon_topic_stays_exempt(self):
        g = self.write("psc/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-psc.md @"))
        s = self.write("psc/spec-psc.md", ZH_SPEC + "\n## 追记：S0 思考字段适配（2026-12-07）\n\n- 已改。\n")
        self.expect([g, "--spec", s], 0, absent=("没有「依据：」",))

    def test_plan_table_scoped_to_development_plan_section(self):
        # Ledger before 开发计划 contains "功能模块" in header/cells: compliant spec must PASS
        g = self.write("rls/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rls.md @"))
        ledger_with_kw = (
            "## ▶ 轮次台账 (可选)\n"
            "| 专项 | 轮次 | 本轮范围（功能模块） |\n"
            "|---|---|---|\n"
            "| c | R1 | 涉及功能模块 A |\n\n"
        )
        s_ok = self.write("rls/spec-rls.md", ZH_SPEC.replace("## 术语与口径", ledger_with_kw + "## 术语与口径"))
        self.expect([g, "--spec", s_ok], 0)

        # Even with a ledger carrying "功能模块" + "依据" columns ahead, a broken 开发计划 table must still FAIL #11
        ledger_tricky = (
            "## ▶ 轮次台账 (可选)\n"
            "| 功能模块 | 依据术语 |\n"
            "|---|---|\n"
            "| c | 请求时限 |\n\n"
        )
        broken_plan = ZH_SPEC.replace("| 功能模块 | 依据术语 |\n|---|---|\n| 截止 | 请求时限 |",
                                      "| 功能模块 | 说明 |\n|---|---|\n| 截止 | 无依据列 |")
        g2 = self.write("rls2/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rls2.md @"))
        s_bad = self.write("rls2/spec-rls2.md", broken_plan.replace("## 术语与口径", ledger_tricky + "## 术语与口径"))
        self.expect([g2, "--spec", s_bad], 1, "开发计划表没有「依据术语」")

        broken_row = ZH_SPEC.replace("| 截止 | 请求时限 |", "| 截止 |  |")
        g3 = self.write("rls3/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-rls3.md @"))
        s_bad2 = self.write("rls3/spec-rls3.md", broken_row.replace("## 术语与口径", ledger_tricky + "## 术语与口径"))
        self.expect([g3, "--spec", s_bad2], 1, "开发计划表有 1 行没写依据术语")

    # --- an option without its value is a usage error
    def test_option_without_value_is_usage_error(self):
        g, _ = self.en()
        for opt in ("--spec", "--spec-dir", "--code-root", "--base", "--impact", "--workspace", "--prefix"):
            self.expect([g, opt], 2)
        self.expect([g, "--spec", ""], 2)
        self.expect([g, "--frob"], 2)
        self.expect([os.path.join(self.dir, "missing.md")], 2)

    # --- item 4: the spec's embedded Terms table must match the genome
    def test_alignment_matching_row_prints_ok(self):
        g, s = self.en()
        self.expect([g, "--spec", s], 0, "Genome alignment: spec-en.md OK (1 rows)")

    def test_alignment_definition_drift_fails_4(self):
        spec = EN_SPEC.replace("Fail and do not retry after the wall-clock limit.", "Fail immediately.")
        g, s = self.en("spec-drift.md", spec, mode="hard")
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "Genome alignment: spec-drift.md DRIFT")

    def test_alignment_missing_terms_section_fails_when_citing(self):
        spec = "## ▶ State head\n\n- Status: construction\n\n## Approach\n\nBasis: Deadline\n\nHonor it.\n"
        g, s = self.en("spec-noterms.md", spec, mode="hard")
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "MISSING-TERMS")

    def test_alignment_no_terms_and_no_citation_is_ok_zero_rows(self):
        spec = "## ▶ 状态头\n\n- 状态: 施工中\n\n## 目标与进度\n\n工具链改动，不引用领域术语。\n"
        g = self.write("zh-n/genome.md", ZH_GENOME.replace("spec-zh.md @", "spec-tool.md @"))
        s = self.write("zh-n/spec-tool.md", spec)
        self.expect([g, "--spec", s], 0, "Genome alignment: spec-tool.md OK (0 rows)")

    def test_alignment_cited_row_not_embedded_fails_4(self):
        genome = en_genome(mode="hard", scanned="spec-norow.md").replace(
            "\n\n## Candidates",
            "\n| T02 | Retry cap | Retry at most three times. Example: none. | counted per attempt | 3 | user:test "
            "| Approach | n/a | confirmed | constraint | root |  |  |\n\n## Candidates")
        g = self.write("en/demo.genome.md", genome)
        s = self.write("en/spec-norow.md", EN_SPEC + "\nImplements T02.\n")
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "cites outside the Terms table but does not copy")

    def test_alignment_ignores_fenced_template_and_keeps_subheadings(self):
        spec = ("## ▶ 状态头\n\n- 状态: 施工中\n\n"
                "```md\n## Terms & definitions\n| ID | Term | Definition |\n|---|---|---|\n| T01 | Deadline | wrong |\n```\n\n"
                "## 术语与口径\n\n| ID | Term | Definition | Decision method | Thresholds | Source | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                "| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. "
                "| timed at the caller | set per RPC | user:test | confirmed |\n\n"
                "### 说明\n正文提到 Deadline, 表里已抄。\n\n## 做法\n\n依据：Deadline\n")
        g, s = self.en("spec-fence-terms.md", spec, mode="hard")
        self.expect([g, "--spec", s], 0, "Genome alignment: spec-fence-terms.md OK (1 rows)")

    def test_alignment_unparsable_terms_table_fails_4(self):
        spec = ("## ▶ 状态头\n\n- 状态: 施工中\n\n## 术语与口径\n\n"
                "| 术语 | 定义 |\n|---|---|\n| 请求时限 | 超时后失败且不重试。 |\n\n## 做法\n\n依据：请求时限\n")
        g = self.write("zh-u/genome.md", ZH_GENOME.replace("spec-zh.md @", "spec-unparsable.md @"))
        s = self.write("zh-u/spec-unparsable.md", spec)
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "UNPARSABLE")

    def test_alignment_name_cited_outside_terms_must_be_embedded(self):
        genome = en_genome(mode="hard", scanned="spec-namerow.md").replace(
            "\n\n## Candidates",
            "\n| T02 | Retry cap | Retry at most three times. Example: none. | counted per attempt | 3 | user:test "
            "| Approach | n/a | confirmed | constraint | root |  |  |\n\n## Candidates")
        g = self.write("en/demo.genome.md", genome)
        s = self.write("en/spec-namerow.md", EN_SPEC + "\nHonor Retry cap at the caller.\n")
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "cites outside the Terms table but does not copy")

    def test_alignment_spec_cell_missing_when_genome_has_value_fails(self):
        spec = EN_SPEC.replace("| timed at the caller |", "|  |")
        g, s = self.en("spec-emptycell.md", spec, mode="hard")
        self.expect([g, "--spec", s], 1, "[FAIL #4]", "not copied")

    def test_alignment_parent_name_inside_copied_child_is_not_drift(self):
        genome = ZH_GENOME.replace(
            "\n\n## 候选",
            "\n| T02 | 请求时限上限 | 上限到点即失败。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | 做法 | n/a | confirmed | 约束 | 长 | T01 |  |\n\n## 候选")
        g = self.write("zh-p/demo.genome.md", genome)
        spec = ("## ▶ 状态头\n\n- 状态: 施工中\n\n## 术语与口径\n\n"
                "| ID | Term | Definition | Decision method | Thresholds | Source | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                "| T02 | 请求时限上限 | 上限到点即失败。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | confirmed |\n\n"
                "## 做法\n\n依据：请求时限上限\n")
        s = self.write("zh-p/spec-parent.md", spec)
        self.expect([g, "--spec", s], 0, "Genome alignment: spec-parent.md OK (1 rows)")

    def test_alignment_missing_spec_file_warns(self):
        g, _ = self.en()
        missing = os.path.join(self.dir, "no-such-spec.md")
        self.expect([g, "--spec", missing], 0, "alignment not checked", "Genome alignment: no-such-spec.md MISSING")

    def test_workspace_resolves_genome_and_active_spec(self):
        ws = os.path.join(self.dir, "ws")
        self.write("ws/.vscode/skills/demo-looper-milestone/references/demo.genome.md",
                   en_genome(scanned="spec-ws.md"))
        self.write("ws/.vscode/docs/demo/spec-ws.md", EN_SPEC)
        self.write("ws/.vscode/docs/demo/.active-spec", "spec-ws.md\n")
        self.expect(["--workspace", ws, "--prefix", "demo", "--summary"], 0,
                    "Genome alignment: spec-ws.md OK (1 rows)", "term-gate: PASS")

    def test_workspace_skills_root_argument(self):
        ws = os.path.join(self.dir, "ws-root")
        custom = os.path.join(ws, "custom-skills")
        self.write("ws-root/custom-skills/demo-looper-milestone/references/demo.genome.md",
                   en_genome(scanned="spec-root.md"))
        self.write("ws-root/.vscode/docs/demo/spec-root.md", EN_SPEC)
        self.write("ws-root/.vscode/docs/demo/.active-spec", "spec-root.md\n")
        self.expect(["--workspace", ws, "--prefix", "demo", "--skills-root", custom, "--summary"], 0,
                    "Genome alignment: spec-root.md OK")

    def test_workspace_skills_root_env(self):
        ws = os.path.join(self.dir, "ws-env")
        custom = os.path.join(ws, "env-skills")
        self.write("ws-env/env-skills/demo-looper-milestone/references/demo.genome.md",
                   en_genome(scanned="spec-env.md"))
        self.write("ws-env/.vscode/docs/demo/spec-env.md", EN_SPEC)
        self.write("ws-env/.vscode/docs/demo/.active-spec", "spec-env.md\n")
        self.expect(["--workspace", ws, "--prefix", "demo", "--summary"], 0,
                    "Genome alignment: spec-env.md OK", env={"NEURON_LOOPER_SKILLS_ROOTS": custom})

    def test_workspace_falls_back_to_active_prefix(self):
        ws = os.path.join(self.dir, "ws2")
        self.write("ws2/.vscode/skills/demo-looper-milestone/references/demo.genome.md",
                   en_genome(scanned="spec-ws2.md"))
        self.write("ws2/.vscode/docs/demo/spec-ws2.md", EN_SPEC)
        self.write("ws2/.vscode/docs/demo/.active-spec", "spec-ws2.md\n")
        self.write("ws2/.vscode/docs/.active-prefix", "demo\n")
        self.expect(["--workspace", ws, "--summary"], 0, "Genome alignment: spec-ws2.md OK")

    # --- specs are agent-to-agent: IDs in spec prose are fine, a retired ID still fails
    def test_ids_in_spec_prose_pass_and_retired_id_fails(self):
        spec = EN_SPEC.replace("Basis: Deadline", "Basis: T01") + "\nImplements T01 at the caller.\n"
        g, s = self.en("spec-ids.md", spec, mode="hard")
        self.expect([g, "--spec", s], 0)
        r = self.write("en/retired.genome.md", en_genome(mode="hard", status="retired", scanned="spec-ids.md"))
        self.expect([r, "--spec", s], 1, "[FAIL #14]")

    def test_basis_citing_missing_id_fails(self):
        g, s = self.en("spec-r2.md", EN_SPEC.replace("Basis: Deadline", "Basis: T99"), mode="hard")
        self.expect([g, "--spec", s], 1, "[FAIL #11]")

    # --- fence edges and an unclosed fence in hard mode
    def test_inline_triple_backticks_do_not_open_a_fence(self):
        g, s = self.en("spec-r2.md", EN_SPEC + "\n```inline``` code at the start of a line\n\n## Later\nno basis line here\n", mode="hard")
        self.expect([g, "--spec", s], 1, "Later")

    def test_indented_fence_line_does_not_close(self):
        g, s = self.en("spec-r2.md", EN_SPEC + "\n```md\n    ```\n## inside the fence\n```\n", mode="hard")
        self.expect([g, "--spec", s], 0)

    def test_unclosed_fence_fails_in_hard_mode(self):
        g, s = self.en("spec-r2.md", EN_SPEC + "\n```\n## swallowed\n", mode="hard")
        self.expect([g, "--spec", s], 1, "没闭合的代码围栏")

    def test_every_id_line_is_scanned(self):
        spec = EN_SPEC + "\n" + "".join("line %d follows T01\n" % i for i in range(1, 91)) + "still uses T02\n"
        g = self.write("en/long.genome.md", en_genome(mode="hard", scanned="spec-long.md")
                       + "| T02 | Old cap | An earlier limit. Example: none. | n/a | n/a | user:test | none | n/a | retired | constraint | root |  |  |\n")
        s = self.write("en/spec-long.md", spec)
        self.expect([g, "--spec", s], 1, "[FAIL #14]")

    def test_base_outside_git_warns(self):
        work = tempfile.mkdtemp()  # outside any repository
        try:
            g = os.path.join(work, "demo.genome.md")
            with open(g, "w", encoding="utf-8") as fh:
                fh.write(en_genome(mode="hard"))
            if HAS_GIT and subprocess.run(["git", "-C", work, "rev-parse", "--show-toplevel"], stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL, timeout=30).returncode == 0:
                self.skipTest("temp directory sits inside a git repository")
            self.expect([g, "--base", "HEAD"], 0, "不在 git 仓库里")
        finally:
            shutil.rmtree(work, ignore_errors=True)

    # --- checks the shell suite did not cover
    def test_former_name_with_any_character_is_a_collision(self):
        g = self.write("n/a.genome.md", "基因闸门: 硬\n\n"
                       "| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 | 旧称 |\n|---|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 请求时限 | a | s | confirmed | 约束 | 根 |  | 相似；旧名 |\n"
                       "| T02 | 相似 | b | s | confirmed | 约束 | 长 | T01 |  |\n")
        self.expect([g], 1, "T02「相似」与 T01 的旧称相同")

    def test_jargon_deny_list(self):
        g = self.write("j/a.genome.md", "| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 |\n|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 黑话时限 | a | s | confirmed | 约束 | 根 |  |\n")
        self.write("j/jargon-deny.txt", "黑话\n")
        self.expect([g], 1, "含黑话词「黑话」")

    def test_jargon_deny_list_with_crlf_and_bom(self):
        g = self.write("jc/a.genome.md", "\ufeff| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 |\n|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 黑话时限 | a | s | confirmed | 约束 | 根 |  |\n", newline="\r\n")
        self.write("jc/jargon-deny.txt", "黑话\n", newline="\r\n")
        self.expect([g], 1, "含黑话词「黑话」")

    def test_impact_skips_binary_and_drops_cr(self):
        g = self.write("ib/a.genome.md", "| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 |\n|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 甲 | a | s | confirmed | 约束 | 根 |  |\n")
        code = self.write("ib/code/x.go", "// see T01\n", newline="\r\n")
        with open(os.path.join(os.path.dirname(code), "blob.bin"), "wb") as fh:
            fh.write(b"\0" + b"see T01\n" * 4000)
        out = self.expect([g, "--impact", "T01", "--code-root", os.path.dirname(code)], 0, "x.go:1:// see T01\n",
                          absent=("blob.bin", "\r"))

    def test_impact_lists_descendants_and_citations(self):
        g = self.write("i/a.genome.md", "| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 |\n|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 甲 | a | s | confirmed | 约束 | 根 |  |\n| T02 | 乙 | b | s | confirmed | 约束 | 长 | T01 |\n")
        s = self.write("i/spec-a.md", "依据：乙\n")
        code = self.write("i/code/x.go", "// see T02\n")
        self.expect([g, "--impact", "T01", "--spec", s, "--code-root", os.path.dirname(code)], 0,
                    "子孙词 (改了 T01", "T02「乙」 父词: T01", "1:依据：乙", "x.go:1:// see T02")
        self.expect([g, "--impact", "T09"], 2)

    def test_code_pointer_to_retired_row_fails(self):
        g = self.write("c/a.genome.md", "| ID | 术语 | 定义 | 来源 | 状态 | 类别 | 根/长 | 父词 |\n|---|---|---|---|---|---|---|---|\n"
                       "| T01 | 甲 | a | s | confirmed | 约束 | 根 |  |\n| T02 | 乙 | b | s | retired | 约束 | 根 |  |\n")
        code = self.write("c/code/x.go", "// see T02\n// see T07\n")
        self.write("c/code/node_modules/y.js", "// see T02\n")
        out = self.expect([g, "--code-root", os.path.dirname(code)], 1, "代码里 see T02 指向已作废的行「乙」",
                          "代码里 see T07 指向表里没有的行: " + code)
        self.assertNotIn("node_modules", out)

    def test_old_format_table_skips(self):
        g = self.write("o/a.genome.md", "| ID | 术语 | 定义 |\n|---|---|---|\n| T01 | a | b |\n")
        self.expect([g], 0, "term-gate: SKIP (1 rows")


    # --- review round 3: heading exemptions and every plan table
    def _zh(self, tag):
        return self.write(tag + "/a.genome.md", ZH_GENOME.replace("基因闸门: 宽限", "基因闸门: hard").replace("spec-zh.md @", "spec-%s.md @" % tag))

    def test_bare_and_em_dash_range_slice_records_are_exempt(self):
        g = self._zh("srb")
        recs = "## 切片记录\n- smoke✓@abc1234 → 3/3\n\n## S1—S3 记录\n- smoke✓@abc1234 → 3/3\n\n## Slice record\n- smoke✓@abc1234 → 3/3\n\n"
        s = self.write("srb/spec-srb.md", ZH_SPEC + "\n" + recs)
        self.expect([g, "--spec", s], 0, absent=("没有「依据：」",))

    def test_bracket_note_then_colon_subtitle_is_not_exempt(self):
        g = self._zh("rln")
        s = self.write("rln/spec-rln.md", ZH_SPEC + "\n## ▶ 轮次台账（可选）：导入接口\n\n这里描述导入接口但没写依据行。\n")
        self.expect([g, "--spec", s], 1, "轮次台账（可选）：导入接口", "没有「依据：」")

    def test_english_postscript_colon_topic_is_exempt(self):
        g = self._zh("pse")
        s = self.write("pse/spec-pse.md", ZH_SPEC + "\n## Postscript: Topic\n\n- done.\n\n## 追记（讨论 · 2026-11-03）：子进程\n\n- done.\n")
        self.expect([g, "--spec", s], 0, absent=("没有「依据：」",))

    def test_second_plan_table_in_plan_section_is_checked(self):
        g = self._zh("pt2")
        second = "\n| 功能模块 | 说明 |\n|---|---|\n| 重试 | 无依据列 |\n"
        s = self.write("pt2/spec-pt2.md", ZH_SPEC.rstrip("\n") + "\n" + second)
        self.expect([g, "--spec", s], 1, "开发计划表没有「依据术语」")
        g2 = self._zh("pt3")
        second_ok = "\n| 功能模块 | 依据术语 |\n|---|---|\n| 重试 |  |\n"
        s2 = self.write("pt3/spec-pt3.md", ZH_SPEC.rstrip("\n") + "\n" + second_ok)
        self.expect([g2, "--spec", s2], 1, "开发计划表有 1 行没写依据术语")


if __name__ == "__main__":
    unittest.main(verbosity=1)
