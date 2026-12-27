#!/usr/bin/env python3
"""receipt-check.test.py — unit tests for receipt-check.py (stdlib only). Run: python3 receipt-check.test.py"""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec_ = importlib.util.spec_from_file_location("receipt_check", os.path.join(HERE, "receipt-check.py"))
rc = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(rc)

COORD = "ses_abc123@10:05"


def fence(kind, obj):
    return "```json %s\n%s\n```\n" % (kind, json.dumps(obj, ensure_ascii=False))


def record(**over):
    r = {"date": "2026-01-01", "slice": "s", "slice_id": "S1", "tier": "T2", "recipe": "r", "result": "green",
         "evidence": "go test ok", "evidence_kind": "diagram", "evidence_reason": "backend only", "diagram": "flow.md",
         "receipt": {"testify": {"status": "✓", "coordinate": COORD, "plan_card": "plan.md"},
                                      "smoke": {"status": "✓", "coordinate": COORD},
                                      "review": {"status": "✓", "coordinate": COORD}},
         "distill": "none: no new lesson"}
    r.update(over)
    return r


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        for name in ("plan.md", "shot.png", "flow.md"):
            open(os.path.join(self.dir, name), "w").close()
        os.makedirs(os.path.join(self.dir, "runs", "screenshots-s7"))

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, body, *args, name="spec-2026-12-09-t.md"):
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rc.main([path, *args])
        return code, out.getvalue()

class ReceiptCheckTest(Base):
    def test_01_good_non_integration_record_passes_strict(self):
        code, out = self.run_check(fence("gate2-record", record()), "--strict")
        self.assertEqual(code, 0, out)

    def test_02_green_without_testify_receipt_is_error(self):
        r = record()
        del r["receipt"]["testify"]
        code, out = self.run_check(fence("gate2-record", r))
        self.assertEqual(code, 1)
        self.assertIn("testify not invoked", out)

    def test_03_work_session_coordinate_warns_then_fails_strict(self):
        r = record()
        r["receipt"]["testify"]["coordinate"] = "spec §验收"
        self.assertEqual(self.run_check(fence("gate2-record", r))[0], 0)
        code, out = self.run_check(fence("gate2-record", r), "--strict")
        self.assertEqual(code, 1)
        self.assertIn("neither ses_", out)

    def test_04_missing_or_absent_plan_card(self):
        r = record()
        r["receipt"]["testify"]["plan_card"] = "nope.md"
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 1)
        del r["receipt"]["testify"]["plan_card"]
        code, out = self.run_check(fence("gate2-record", r), "--strict")
        self.assertEqual(code, 1)
        self.assertIn("plan_card missing", out)

    def test_05_integration_needs_real_screenshot(self):
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        r = record(screenshot="shot.png", evidence_kind="real", evidence_reason="user-visible page")
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", r), "--strict")[0], 0)
        r["evidence_kind"] = "diagram"
        code, out = self.run_check(fence("gate2", card) + fence("gate2-record", r))
        self.assertEqual(code, 1)
        self.assertIn("needs real evidence", out)
        r["evidence_kind"] = "prototype"
        self.assertIn("prototype never closes", self.run_check(fence("gate2", card) + fence("gate2-record", r))[1])

    def test_06_integration_without_screenshot_or_gap_is_error(self):
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        code, out = self.run_check(fence("gate2", card) + fence("gate2-record", record(evidence_kind="real", evidence_reason="x")))
        self.assertEqual(code, 1)
        self.assertIn("screenshot_gap", out)

    def test_07_complete_gap_is_a_warning_incomplete_is_error(self):
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        gap = {"item": "login page", "reason": "no display on node", "fallback": "raw transcript with body"}
        code, out = self.run_check(fence("gate2", card) + fence("gate2-record", record(screenshot_gap=gap)), "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        gap.pop("fallback")
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", record(screenshot_gap=gap)))[0], 1)

    def test_08_missing_screenshot_file_strict(self):
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        r = record(screenshot="gone.png", evidence_kind="real", evidence_reason="x")
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", r))[0], 0)
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", r), "--strict")[0], 1)

    def test_09_prose_receipt_and_templates(self):
        body = fence("gate2-record", record()) + "- testify✓ 定档 T2\n- testify✓@%s plan\n- [ ] testify✓ <T?> template\n" % COORD
        code, out = self.run_check(body, "--strict")
        self.assertEqual(code, 1)
        self.assertEqual(out.count("without a coordinate"), 1)
        self.assertIn("line 2", out)

    def test_10_no_record_legacy_warn_strict_error_and_slice_filter(self):
        self.assertEqual(self.run_check("# spec only\n")[0], 0)
        self.assertEqual(self.run_check("# spec only\n", "--strict")[0], 1)
        bad = record(slice_id="S2")
        del bad["receipt"]["testify"]
        body = fence("gate2-record", record()) + fence("gate2-record", bad)
        self.assertEqual(self.run_check(body, "--slice", "S1", "--strict")[0], 0)
        self.assertEqual(self.run_check(body, "--slice", "S2")[0], 1)

    def test_11_latest_record_wins_and_bad_json_and_usage(self):
        red = record(result="red")
        body = fence("gate2-record", record(receipt={})) + fence("gate2-record", red)
        self.assertEqual(self.run_check(body, "--strict")[0], 1)
        self.assertEqual(self.run_check(body + fence("gate2-record", record()), "--strict")[0], 0)
        self.assertEqual(self.run_check("```json gate2-record\n{oops\n```\n")[0], 1)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rc.main([]), 2)
            self.assertEqual(rc.main([os.path.join(self.dir, "missing.md")]), 2)

    def test_13_diagram_tier_for_non_integration(self):
        self.assertEqual(self.run_check(fence("gate2-record", record()), "--strict")[0], 0)
        no_diagram = record()
        del no_diagram["diagram"]
        self.assertIn("needs `diagram`", self.run_check(fence("gate2-record", no_diagram))[1])
        no_results = record(evidence="")
        self.assertEqual(self.run_check(fence("gate2-record", no_results))[0], 1)
        self.assertEqual(self.run_check(fence("gate2-record", record(diagram="spec §3 flow")), "--strict")[0], 0)
        self.assertEqual(self.run_check(fence("gate2-record", record(diagram="gone.md")), "--strict")[0], 1)

    def test_14_evidence_tier_and_reason_are_required_strict(self):
        r = record()
        del r["evidence_kind"]
        del r["evidence_reason"]
        code, out = self.run_check(fence("gate2-record", r))
        self.assertEqual(code, 0)
        self.assertIn("evidence_kind missing", out)
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 1)
        r = record(evidence_reason="")
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 1)
        self.assertEqual(self.run_check(fence("gate2-record", record(evidence_kind="text")))[0], 1)

    def test_15_backend_only_passes_strict_with_diagram_and_commit_coordinate(self):
        r = record()
        r["receipt"]["testify"]["coordinate"] = "3f9c2ab"
        r["receipt"]["smoke"]["coordinate"] = "3f9c2ab1d4e5"
        body = fence("gate2", {"slice_id": "S1", "integration": False}) + fence("gate2-record", r) + "- testify✓@3f9c2ab backend slice\n"
        code, out = self.run_check(body, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("screenshot", out)

    def test_16_commit_coordinate_shape(self):
        for bad in ("cafebabe", "1234", "spec §验收", "deadbeefzz1"):
            r = record()
            r["receipt"]["testify"]["coordinate"] = bad
            self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 1, bad)
        r = record()
        r["receipt"]["testify"]["coordinate"] = "commit 3f9c2ab"
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 0)

    def test_17_integration_ui_still_errors_without_screenshot_or_gap(self):
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        r = record(evidence_kind="real", evidence_reason="ui")
        r["receipt"]["testify"]["coordinate"] = "3f9c2ab"
        code, out = self.run_check(fence("gate2", card) + fence("gate2-record", r), "--strict")
        self.assertEqual(code, 1)
        self.assertEqual(out.count("ERROR"), 1)

    def test_12_testify_na_rules(self):
        r = record()
        r["receipt"]["testify"] = {"status": "n/a", "reason": "docs only"}
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 1)
        tweak = {"slice_id": "S1", "change_tier": "tweak", "slice": {"files": 1, "net_lines": 10, "mechanisms": 0}}
        self.assertEqual(self.run_check(fence("gate2", tweak) + fence("gate2-record", r), "--strict")[0], 0)
        card = {"slice_id": "S1", "integration": True, "screenshot_required": True}
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", r))[0], 1)


def head(phase=None, status="施工中", align="OK"):
    rows = ["## ▶ 状态头", "| 项 | 值 |", "|---|---|", "| 状态 | %s |" % status]
    if phase is not None:
        rows.append("| 阶段 | %s |" % phase)
    if align:
        rows.append("- Genome alignment: %s" % align)
    return "\n".join(rows) + "\n\n## 正文\n"


GOAL = {"goal": "g", "done_criteria": ["d"], "work_kind": "code", "out_of_scope": []}
GATE1 = {"restatement": "r", "facts": [], "court": "none", "pending": [], "grounding": COORD}
GATE2 = {"slice_id": "S1", "change_tier": "slice", "slice": {"items": 1, "module": "m", "files": 2, "net_lines": 40, "mechanisms": 0}}
GATE3 = {"verdict": "pass", "gear": "parameter tuning", "coordinate": COORD}


def full(phase, *, goal=GOAL, g1=GATE1, g2=GATE2, rec=True, g3=GATE3, status="施工中", align="OK"):
    body = head(phase, status, align)
    for kind, obj in (("goal-card", goal), ("gate1", g1), ("gate2", g2), ("gate3", g3)):
        if obj is not None:
            body += fence(kind, obj)
    if rec:
        body += fence("gate2-record", record())
    return body


class TestcaseWritebackTest(Base):
    def body(self, rec, schema="v82"):
        return head().replace("| 状态 |", "| receipt-schema | %s |\n| 状态 |" % schema) + fence("gate2-record", rec)

    def no_smoke(self, tier="T0"):
        r = record(tier=tier)
        r["receipt"]["smoke"] = {"status": "n/a", "reason": "local"}
        return r

    def test_low_tiers_without_smoke_are_exempt_from_writeback(self):
        for tier in ("T0", "T1"):
            code, out = self.run_check(self.body(self.no_smoke(tier)), "--strict")
            self.assertNotIn("testcase", out)
            # The independent smoke gate still requires smoke for T1.
            self.assertEqual(code, int(tier == "T1"), out)

    def test_tier_and_smoke_triggers(self):
        for r in (self.no_smoke("T2"), self.no_smoke("T3"), record(tier="T0"), record(tier="T1")):
            code, out = self.run_check(self.body(r), "--strict")
            self.assertEqual(code, 1, out)
            self.assertIn("receipt.testcase", out)

    def test_only_green_records_need_testcase(self):
        for result in ("red", "no_power"):
            code, out = self.run_check(self.body(record(result=result, bugfix=True)), "--strict")
            self.assertEqual(code, 1, out)
            self.assertIn("result must be green", out)
            self.assertNotIn("receipt.testcase", out)
        rec = record(slice="backend")
        del rec["slice_id"]
        self.assertIn("gate2-record[backend]: receipt.testcase", self.run_check(self.body(rec), "--strict")[1])

    def test_bugfix_on_any_card(self):
        for marker in ({"work_kind": "bugfix"}, {"bugfix": True}, {"kind": "BugFix"}, {"type": "bugfix"}):
            for tag in ("gate2-record", "gate2", "goal-card"):
                r = self.no_smoke()
                if tag == "gate2-record":
                    r.update(marker)
                body = self.body(r)
                if tag != "gate2-record":
                    body += fence(tag, dict(marker, slice_id="S1"))
                code, out = self.run_check(body, "--strict")
                self.assertEqual(code, 1, out)
                self.assertIn("receipt.testcase", out)

    def test_coordinates_in_json_and_prose(self):
        path = "skills/demo-testcase/scenarios/one.case.json"
        os.makedirs(os.path.dirname(os.path.join(self.dir, path)))
        open(os.path.join(self.dir, path), "w").close()
        for tier in ("T2", "T3"):
            for coord in (COORD, "3f9c2ab", path):
                r = record(tier=tier)
                for mark in ("testcase✓ %s", "testcase✓@%s", "testcase✓ %s.", "testcase✓ `%s`。"):
                    code, out = self.run_check(self.body(r) + mark % coord, "--strict")
                    self.assertEqual(code, 0, out)
                r["receipt"]["testcase"] = {"status": "✓", "coordinate": coord}
                code, out = self.run_check(self.body(r), "--strict")
                self.assertEqual(code, 0, out)

    def test_malformed_receipts(self):
        for value in ({"status": "✓"}, {"status": "✓", "coordinate": "gone.case.json"},
                      {"status": "n/a"}, {"status": "n/a", "reason": "  "}, "✓"):
            r = record()
            r["receipt"]["testcase"] = value
            self.assertEqual(self.run_check(self.body(r), "--strict")[0], 1, value)
        for line in ("testcase: n/a ()", "testcase: n/a (  )", "testcase n/a:  \nnext",
                     "testcase n/a: ()", "`testcase n/a:  `", "testcase n/a: ( )。",
                     "testcase n/a: , smoke✓ 3f9c2ab", "testcase n/a: · review✓ 3f9c2ab",
                     "testcase n/a: smoke✓@3f9c2ab",
                     "testcase n/a", "testcase✓ gone.case.json", "smoke✓@3f9c2ab testcase✓"):
            self.assertEqual(self.run_check(self.body(record()) + line, "--strict")[0], 1, line)

    def test_reason_in_json_and_prose(self):
        for line in ("testcase: n/a (one-off)", "testcase n/a: no stable fixture"):
            self.assertEqual(self.run_check(self.body(record()) + line, "--strict")[0], 0)
        r = record()
        r["receipt"]["testcase"] = {"status": "n/a", "reason": "one-off"}
        self.assertEqual(self.run_check(self.body(r), "--strict")[0], 0)

    def test_testcase_prose_variants(self):
        for line in ("TestCase: N/A（一次性检查）", "TESTCASE n/a (latency < 10ms)",
                     "x < 2 · TestCase n/a (latency > 10ms)",
                     "x < 2 · TestCase✓: commit 3f9c2ab", "testcase✓：commit `3f9c2ab`",
                     "testcase✓ 3f9c2ab、smoke✓ 3f9c2ab",
                     "testcase✓ 3f9c2ab<br>smoke✓ 3f9c2ab"):
            code, out = self.run_check(self.body(record()) + line, "--strict")
            self.assertEqual(code, 0, (line, out))
        r = record()
        r["receipt"]["testcase"] = {"status": "✓", "coordinate": "commit 3f9c2ab"}
        self.assertEqual(self.run_check(self.body(r), "--strict")[0], 0)

    def test_comparisons_and_words_in_reasons(self):
        for line in ("| S1 | testcase n/a (latency < 10ms) | x > 1 |",
                     "testcase n/a (latency < 10ms)<br>y > 2",
                     "testcase n/a (latency<10ms) | x > 1 |",
                     "testcase n/a: latency <10ms | x > 1", "testcase n/a: latency <10ms<br>y > 2",
                     "testcase n/a (one-off (tool (legacy)))", "testcase n/a (0 < latency > 1)",
                     "testcase n/a: todos and tbdItems"):
            with self.subTest(line=line):
                code, out = self.run_check(self.body(record()) + line, "--strict")
                self.assertEqual(code, 0, out)

    def test_placeholders_never_supply_writeback(self):
        for reason in ("-", "—", "–", "！…。，", "fix <reason>", "todo next", "TBD", "待填",
                       "<原因；待补>", "<reason | description>", "<reason (why)>", "fix: TODO!", "TBD.",
                       "原因<原因；待补>", "fix<reason | description>", "<reason | smoke✓ 3f9c2ab>"):
            for line in ("testcase n/a（%s）" % reason, "testcase n/a (%s)" % reason,
                         "testcase n/a: %s · smoke✓ 3f9c2ab" % reason):
                self.assertIn("receipt.testcase", self.run_check(self.body(record()) + line, "--strict")[1], line)
            self.assertFalse(rc.testcase_reason(reason), reason)
        for marker in ("<path>", "todo", "TBD", "待填"):
            self.assertFalse(rc.testcase_coord(marker + ".case.json", lambda *args, **kwargs: True), marker)

    def test_unowned_slice_and_level_three_headings(self):
        for heading in ("## S2", "### S2"):
            body = self.body(record(slice_id="auth-fix")) + heading + "\ntestcase✓ 3f9c2ab"
            self.assertIn("gate2-record[auth-fix]: receipt.testcase", self.run_check(body, "--strict")[1])
        body = self.body(record()) + fence("gate2-record", record(slice_id="S2"))
        body += "## 切片记录\n### S1\ntestcase✓ 3f9c2ab\n### S2\n"
        code, out = self.run_check(body, "--strict")
        self.assertEqual(code, 1, out)
        self.assertNotIn("gate2-record[S1]", out)
        self.assertIn("gate2-record[S2]: receipt.testcase", out)
        self.assertEqual(self.run_check(body + "testcase n/a（一次性检查）", "--strict")[0], 0)

    def test_prose_bound_to_slice_even_with_filter(self):
        body = self.body(record()) + "## S1 记录\ntestcase✓ 3f9c2ab\n## S2 记录\n" + fence("gate2-record", record(slice_id="S2"))
        self.assertEqual(self.run_check(body, "--strict", "--slice", "S1")[0], 0)
        code, out = self.run_check(body, "--strict", "--slice", "S2")
        self.assertEqual(code, 1, out)
        self.assertIn("gate2-record[S2]", out)

    def test_bare_schema_formatting_does_not_change_legacy_detection(self):
        for version in ("`v82`", "**v82**", "**`v100`**", "`v81`"):
            body = head().replace("| 状态 |", "receipt-schema: %s\n| 状态 |" % version)
            self.assertEqual(rc.testcase_schema(body), version != "`v81`")
            self.assertTrue(rc.legacy_spec(body, "spec-2026-12-01.md", False))

    def test_schema_and_date_cutoff(self):
        for schema in ("v82", "v83", "v90", "v100"):
            body = self.body(record(), schema)
            code, out = self.run_check(body)
            self.assertEqual(code, 0, out)
            self.assertIn("WARN", out)
            self.assertIn("receipt.testcase", out)
            self.assertEqual(self.run_check(body, "--strict", name="spec-2026-12-01.md")[0], 1)
        for date in ("2026-12-01", "2026-12-08", "2026-12-24"):
            code, out = self.run_check(full("close"), "--strict", name="spec-%s.md" % date)
            self.assertEqual(code, 0, out)
            self.assertIn("WARN", out)
            self.assertIn("receipt.testcase", out)
        for phase in ("gates", "ship", "close"):
            code, out = self.run_check(full(phase), name="spec-2026-12-25.md")
            self.assertEqual(code, 1, out)
            self.assertIn("receipt.testcase", out)
        self.assertNotIn("testcase", self.run_check(full("close"))[1])


class PhaseTest(Base):
    def test_p01_full_chain_passes_at_close(self):
        code, out = self.run_check(full("close"), "--phase")
        self.assertEqual(code, 0, out)
        self.assertIn("auto", out)

    def test_p02_missing_or_unknown_phase_warns_restart(self):
        for phase in (None, "building"):
            code, out = self.run_check(full(phase), "--phase")
            self.assertEqual(code, 0, out)
            self.assertIn("阶段: brainstorm", out)

    def test_p03_engineering_cannot_jump_to_close_without_testify(self):
        code, out = self.run_check(full("close", rec=False, g3=None), "--phase")
        self.assertEqual(code, 1)
        self.assertIn("cannot jump past testify", out)
        self.assertIn("gate3", out)

    def test_p04_auto_strict_from_phase_or_closed_status(self):
        r = record()
        r["receipt"]["testify"]["coordinate"] = "spec §验收"
        body = fence("gate2-record", r)
        self.assertEqual(self.run_check(head("engineering") + body)[0], 0)
        self.assertEqual(self.run_check(head("gates") + body)[0], 1)
        self.assertEqual(self.run_check(head("engineering", status="已收口") + body)[0], 1)

    def test_p05_gate1_grounding_and_alignment(self):
        g1 = dict(GATE1)
        del g1["grounding"]
        self.assertIn("grounding missing", self.run_check(full("engineering", g1=g1), "--phase")[1])
        self.assertEqual(self.run_check(full("engineering", g1=dict(GATE1, grounding="n/a: thin path")), "--phase", "--strict")[0], 0)
        self.assertEqual(self.run_check(full("engineering", align="DRIFT"), "--phase")[0], 1)
        self.assertIn("Genome alignment", self.run_check(full("engineering", align=None), "--phase")[1])

    def test_p06_gate3_card_rules(self):
        self.assertEqual(self.run_check(full("ship", g3=dict(GATE3, verdict="fail")), "--phase")[0], 1)
        self.assertEqual(self.run_check(full("gates", g3=dict(GATE3, coordinate="later")), "--phase")[0], 1)

    def test_p07_docs_and_tweak_shortcut_to_ship(self):
        r = record()
        r["receipt"]["testify"] = {"status": "n/a", "reason": "docs only"}
        del r["distill"]
        del r["receipt"]["review"]
        docs = dict(GOAL, work_kind="docs")
        body = head("ship") + fence("goal-card", docs) + fence("gate1", GATE1) + fence("gate2", GATE2) + fence("gate2-record", r)
        code, out = self.run_check(body, "--phase")
        self.assertEqual(code, 0, out)
        tweak = dict(GATE2, change_tier="tweak", slice={"files": 1, "net_lines": 10, "mechanisms": 0})
        body = head("ship") + fence("goal-card", GOAL) + fence("gate1", GATE1) + fence("gate2", tweak) + fence("gate2-record", r)
        code, out = self.run_check(body, "--phase")
        self.assertEqual(code, 1)
        self.assertIn("receipt.review missing", out)
        self.assertNotIn("distill", out)

    def test_p08_review_and_distill_required_for_code(self):
        r = record()
        del r["receipt"]["review"]
        del r["distill"]
        code, out = self.run_check(head("gates") + fence("gate2-record", r))
        self.assertEqual(code, 1)
        self.assertIn("receipt.review", out)
        self.assertIn("distill missing", out)
        r = record()
        r["receipt"]["review"] = {"status": "skipped (user)", "coordinate": COORD}
        self.assertEqual(self.run_check(fence("gate2-record", r), "--strict")[0], 0)

    def test_p09_pm_and_brainstorm_receipts(self):
        g2 = dict(GATE2, integration=True, screenshot_required=True)
        self.assertIn("pm✓", self.run_check(full("engineering", g2=g2), "--phase")[1])
        ok = full("engineering", g2=g2) + "- pm✓@%s directions\n" % COORD
        self.assertNotIn("neuron-looper-pm", self.run_check(ok, "--phase")[1])
        para = dict(GATE2, change_tier="paradigm")
        self.assertIn("brainstorm✓", self.run_check(full("engineering", g2=para), "--phase")[1])
        self.assertIn("`crew✓` without", self.run_check(fence("gate2-record", record()) + "- crew✓ split\n")[1])

    def test_p10_tweak_size_and_prose_rows(self):
        big = dict(GATE2, change_tier="tweak", slice={"files": 3, "net_lines": 10, "mechanisms": 0})
        self.assertEqual(self.run_check(fence("gate2", big) + fence("gate2-record", record()))[0], 1)
        body = fence("gate2-record", record()) + "- workspace✓ done\n- align✓ fine\n"
        out = self.run_check(body)[1]
        self.assertIn("workspace-hygiene", out)
        self.assertIn("term-gate verdict", out)
        good = fence("gate2-record", record()) + "- workspace✓ unregistered 0 / dirty 0\n- align✓ OK\n"
        self.assertEqual(self.run_check(good, "--strict")[0], 0)


class ExitRegressionTest(Base):
    def blocked(self, body, message):
        for flag in ("--phase", "--strict"):
            with self.subTest(flag=flag):
                code, out = self.run_check(body, flag)
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)

    def test_current_card_needs_its_own_receipt(self):
        body = full("ship") + fence("gate2", dict(GATE2, slice_id="S2"))
        self.blocked(body, "S2")
        self.assertEqual(self.run_check(body, "--phase", "--slice", "S1")[0], 1)
        self.assertEqual(self.run_check(body + fence("gate2-record", record(slice_id="S2")) +
                                        fence("gate3", dict(GATE3, slice_id="S2")), "--phase")[0], 0)

    def test_only_green_can_ship(self):
        for result in ("red", "no_power", None):
            self.blocked(full("ship") + fence("gate2-record", record(result=result)), "green")

    def test_smoke_must_be_invoked(self):
        for tier in ("T1", "T2", "T3"):
            for smoke in (None, {"status": "✓"}, {"status": "n/a", "reason": "skipped"}):
                r = record(tier=tier)
                del r["receipt"]["smoke"]
                if smoke:
                    r["receipt"]["smoke"] = smoke
                self.blocked(full("ship") + fence("gate2-record", r), "receipt.smoke")
        r = record(tier="T0")
        r["receipt"]["smoke"] = {"status": "n/a", "reason": "pure logic"}
        self.assertEqual(self.run_check(full("ship") + fence("gate2-record", r), "--phase")[0], 0)

    def test_tweak_needs_explicit_size(self):
        card = {"slice_id": "S1", "change_tier": "tweak"}
        size = {"files": 1, "net_lines": 3, "mechanisms": 0}
        self.blocked(full("ship", g2=card), "tweak")
        for key in size:
            partial = size.copy()
            del partial[key]
            self.blocked(full("ship", g2=dict(card, slice=partial)), "tweak")
        for invalid in ("small", dict(size, files=True), dict(size, net_lines=-1)):
            self.blocked(full("ship", g2=dict(card, slice=invalid)), "tweak")

    def shortcut(self, kind="code", verdict=None, **fields):
        card = dict(GATE2, work_kind=kind, change_tier="tweak" if kind == "code" else "slice")
        r = record(tier="T0", **fields)
        r["receipt"]["testify"] = {"status": "n/a", "reason": "local checks only"}
        r["receipt"]["smoke"] = {"status": "n/a", "reason": "no integration"}
        if kind == "config":
            del r["receipt"]["review"]
        return full("ship", g2=card, rec=False, g3=verdict) + fence("gate2-record", r)

    def test_config_requires_review(self):
        self.blocked(self.shortcut("config"), "receipt.review")

    def test_optional_gate_cannot_override_failure(self):
        for verdict in ("fail", "no_power"):
            self.blocked(self.shortcut(verdict=dict(GATE3, verdict=verdict)), "gate3 verdict")
        self.assertEqual(self.run_check(self.shortcut(), "--phase")[0], 0)

    def test_frontend_tweak_still_needs_capture(self):
        fields = {"changed_files": ["web/List.tsx"]}
        self.blocked(self.shortcut(**fields), "screenshot")
        self.blocked(self.shortcut(screenshot="absent.png", **fields), "screenshot")
        self.assertEqual(self.run_check(self.shortcut(screenshot="shot.png", **fields), "--phase")[0], 0)

    def test_tweak_needs_actual_test_evidence(self):
        self.blocked(self.shortcut(evidence=""), "evidence")

    def test_frontend_directory_is_not_a_capture(self):
        self.blocked(self.shortcut(changed_files=["ui/list.js"], screenshot="runs/screenshots-s7"), "screenshot")

    def test_gate3_cannot_be_borrowed_from_another_slice(self):
        self.blocked(full("ship", g3=dict(GATE3, slice_id="S2")), "no gate3")

    def test_state_head_alignment_formats(self):
        for value, expected in (("file.md OK (2 rows)", 0), ("file.md DRIFT (1)", 1)):
            for line in ("| Genome alignment | %s |", "Genome alignment: %s"):
                body = full("ship").replace("- Genome alignment: OK", line % value)
                self.assertEqual(self.run_check(body, "--phase")[0], expected)
        self.assertEqual(self.run_check(full("engineering", align=None), "--phase")[0], 1)

    def test_canonical_receipt_passes(self):
        path = os.path.join(HERE, "..", "references", "gate-contracts-detail.md")
        with open(path, encoding="utf-8") as fh:
            examples = [obj for tag, obj in rc.blocks(fh.read()) if tag == "gate2-record"]
        self.assertEqual(len(examples), 1)
        body = full("ship", rec=False) + fence("gate2-record", examples[0])
        code, out = self.run_check(body, "--phase", "--strict")
        self.assertEqual(code, 0, out)

    def test_alignment_requires_ok_status(self):
        for status in ("DRIFT", "MISSING", "N/A", "UNPARSABLE", "MISSING-TERMS", "UNKNOWN"):
            for value in (status, "spec.md %s (1)" % status):
                self.blocked(full("ship", align=value), "Genome alignment")
                self.assertEqual(self.run_check(full("engineering", align=value), "--phase")[0], 1)
        for value in ("OK", "spec.md OK (12 rows)", "spec with spaces.md OK (0 rows)"):
            self.assertEqual(self.run_check(full("ship", align=value), "--phase")[0], 0)
        self.blocked(full("ship", align="OK\n- Genome alignment: spec.md DRIFT (1)"), "Genome alignment")


class LegacyAndTriggerTest(Base):
    def test_l01_legacy_spec_warns_only_even_in_auto_strict(self):
        body = full("close", rec=False, g3=None)
        code, out = self.run_check(body, "--phase", name="spec-2026-12-06-old.md")
        self.assertEqual(code, 0, out)
        self.assertIn("[legacy]", out)
        self.assertIn("legacy spec", out)
        code, out = self.run_check(body, "--phase", "--strict", name="spec-2026-12-06-old.md")
        self.assertEqual(code, 0)

    def test_l02_marker_or_new_date_or_flag_restores_errors(self):
        body = full("close", rec=False, g3=None)
        self.assertEqual(self.run_check(body, "--phase", name="spec-2026-12-08-new.md")[0], 1)
        marked = body.replace("| 状态 |", "| receipt-schema | v81 |\n| 状态 |", 1)
        self.assertEqual(self.run_check(marked, "--phase", name="spec-2026-12-06-old.md")[0], 1)
        self.assertEqual(self.run_check(body, "--phase", "--no-legacy", name="spec-2026-12-06-old.md")[0], 1)
        self.assertEqual(self.run_check(body, "--phase", name="spec-undated.md")[0], 1)

    def test_l03_crew_for_a_batch_of_three(self):
        goal = dict(GOAL, batch=3)
        out = self.run_check(full("engineering", goal=goal), "--phase")[1]
        self.assertIn("neuron-looper-crew", out)
        ok = full("engineering", goal=goal) + "- crew✓@%s split\n" % COORD
        self.assertNotIn("neuron-looper-crew", self.run_check(ok, "--phase")[1])
        na = full("engineering", goal=goal) + "- crew n/a: issues share one file\n"
        self.assertNotIn("neuron-looper-crew", self.run_check(na, "--phase")[1])
        self.assertNotIn("neuron-looper-crew", self.run_check(full("engineering", goal=dict(GOAL, batch=2)), "--phase")[1])

    def test_l04_debug_for_a_remote_smoke_recipe(self):
        for g2 in (dict(GATE2, smoke_recipe="ssh node-b; run suite"), dict(GATE2, remote_node="node-b", smoke_recipe="x")):
            out = self.run_check(full("engineering", g2=g2), "--phase")[1]
            self.assertIn("neuron-looper-debug", out)
        g2 = dict(GATE2, smoke_recipe="ssh node-b; run suite")
        ok = full("engineering", g2=g2) + "- debug✓@%s remote run\n" % COORD
        self.assertNotIn("neuron-looper-debug", self.run_check(ok, "--phase")[1])
        self.assertNotIn("neuron-looper-debug", self.run_check(full("engineering", g2=dict(GATE2, smoke_recipe="go test ./...")), "--phase")[1])
        self.assertEqual(self.run_check(full("gates", g2=g2) , "--phase")[0], 1)


class SliceRecordShotTest(Base):
    """A prose slice record (any heading with a slice id + a record word) is a close record: it needs its screenshot line."""

    def rec(self, body, title="## S7 list page · 记录"):
        return "# spec\n\n" + fence("gate2-record", record(slice_id="S99-base")) + "\n" + title + "\n\n" + body + "\n"

    def test_s01_frontend_record_without_screenshot_is_error(self):
        code, out = self.run_check(self.rec("- changed `web/src/List.tsx`; build and unit tests green"), "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("touches the frontend", out)

    def test_s02_frontend_bullet_label_counts_without_a_path(self):
        code, out = self.run_check(self.rec("- 前端: list page filters\n- tests green"), "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("touches the frontend", out)

    def test_s03_screenshot_line_passes_and_missing_file_is_a_gap(self):
        ok = self.rec("- changed `web/List.tsx`\n- screenshot ✓ shot.png")
        self.assertEqual(self.run_check(ok, "--strict")[0], 0)
        bad = self.rec("- changed `web/List.tsx`\n- screenshot ✓ nope.png")
        code, out = self.run_check(bad, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("not found", out)
        self.assertEqual(self.run_check(bad)[0], 0)  # default mode: a WARN, not an error

    def test_s04_image_path_in_the_record_counts(self):
        self.assertEqual(self.run_check(self.rec("- 前端 page\n![list](shot.png)"), "--strict")[0], 0)

    def test_s05_na_with_reason_passes_only_without_a_frontend_touch(self):
        self.assertEqual(self.run_check(self.rec("- backend only\n- screenshot N/A no visible surface changed"), "--strict")[0], 0)
        code, out = self.run_check(self.rec("- changed `web/List.tsx`\n- screenshot N/A skipped"), "--strict")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.run_check(self.rec("- backend only\n- screenshot N/A <reason>"), "--strict")[0], 1)

    def test_s06_record_with_no_screenshot_line_at_all_is_a_gap(self):
        body = self.rec("- backend only; tests green")
        code, out = self.run_check(body, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("screenshot", out)
        self.assertEqual(self.run_check(body)[0], 0)

    def test_s07_gap_line_is_a_warning_the_user_accepts(self):
        code, out = self.run_check(self.rec("- changed `web/List.tsx`\n- screenshot_gap: list page · no display on the node · run on the dev laptop"), "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("gap accepted only by the user", out)

    def test_s08_diagram_tier_with_a_reason_passes_for_backend(self):
        body = self.rec("- backend only\n- evidence_kind: diagram\n- evidence_reason: no visible surface")
        self.assertEqual(self.run_check(body, "--strict")[0], 0)

    def test_s09_range_heading_expands_and_a_gate2_record_covers_its_slice(self):
        body = "## S3 smoke · 记录\n\n" + fence("gate2-record", record(slice_id="S3-smoke")) + "\n" + self.rec("- 前端 x", "## S4–S5 batch · 记录")
        code, out = self.run_check(body, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("S4–S5", out)
        self.assertNotIn("S3 smoke", out)

    def test_s10_heading_without_a_record_word_or_slice_id_is_ignored(self):
        for title in ("## S7 design notes", "## 产品评审记录", "## S<n> template · 记录"):
            self.assertEqual(self.run_check(self.rec("- 前端 x", title), "--strict")[0], 0, title)

    def test_s11_custom_frontend_glob_and_state_head_row(self):
        body = self.rec("- changed `pages/home.mdx`; green")
        self.assertEqual(self.run_check(body, "--strict")[0], 1)  # no screenshot / N/A line at all
        na = self.rec("- changed `pages/home.mdx`\n- screenshot N/A docs page")
        self.assertEqual(self.run_check(na, "--strict")[0], 0)
        self.assertEqual(self.run_check(na, "--strict", "--frontend-glob", "pages/*")[0], 1)
        head = "## ▶ 状态头\n\n| 项 | 值 |\n|---|---|\n| frontend-globs | pages/* |\n\n"
        self.assertEqual(self.run_check(head + na, "--strict")[0], 1)

    def test_s12_legacy_spec_only_warns(self):
        code, out = self.run_check(self.rec("- 前端 x"), "--strict", name="spec-2026-12-01-old.md")
        self.assertEqual(code, 0, out)
        self.assertIn("[legacy]", out)


class IntegrationFalseFrontendTest(Base):
    def run_card(self, integ, **rec_over):
        card = {"slice_id": "S1", "change_tier": "slice", "integration": integ, "slice": {"module": "web/src/List.tsx list page"},
                "smoke_recipe": "npm run build"}
        return self.run_check(fence("gate2", card) + fence("gate2-record", record(**rec_over)), "--strict")

    def test_f01_integration_false_with_a_frontend_path_and_no_shot_is_error(self):
        code, out = self.run_card(False)
        self.assertEqual(code, 1, out)
        self.assertIn("marked integration false", out)

    def test_f02_screenshot_or_gap_clears_it(self):
        self.assertEqual(self.run_card(False, screenshot="shot.png")[0], 0)
        gap = {"item": "list page", "reason": "no display", "fallback": "dom dump"}
        self.assertEqual(self.run_card(False, screenshot_gap=gap)[0], 0)

    def test_f03_integration_true_keeps_its_own_rule(self):
        self.assertEqual(self.run_card(True, evidence_kind="real", evidence_reason="r", screenshot="shot.png")[0], 0)
        self.assertEqual(self.run_card(True)[0], 1)

    def test_f04_backend_only_record_is_untouched(self):
        card = {"slice_id": "S1", "change_tier": "slice", "integration": False, "slice": {"module": "internal/store"}}
        self.assertEqual(self.run_check(fence("gate2", card) + fence("gate2-record", record()), "--strict")[0], 0)


class SiblingEvidenceTest(Base):
    def spec(self, sib_title="## S7-S9 real-device screenshot evidence", sib_body="- evidence dir: runs/screenshots-s7/\n",
             rec="## S7-S9 batch record\n\n- backend only; tests green\n"):
        return "# spec\n\n" + fence("gate2-record", record(slice_id="S99-base")) + "\n" + sib_title + "\n\n" + sib_body + "\n" + rec

    def test_sibling_evidence_heading_with_a_screenshot_dir_counts(self):
        code, out = self.run_check(self.spec(), "--strict")
        self.assertEqual(code, 0, out)

    def test_e02_sibling_without_any_screenshot_path_does_not_count(self):
        code, out = self.run_check(self.spec(sib_body="- verified by hand, nothing saved\n"), "--strict")
        self.assertEqual(code, 1, out)

    def test_e03_sibling_of_another_slice_does_not_count(self):
        code, out = self.run_check(self.spec(sib_title="## S3 screenshot evidence"), "--strict")
        self.assertEqual(code, 1, out)


class BodyDirEvidenceTest(Base):
    def rec(self, body):
        return "# spec\n\n" + fence("gate2-record", record(slice_id="S99-base")) + "\n## S5 list page record\n\n" + body + "\n"

    def test_d01_existing_screenshot_dir_in_the_record_body_counts(self):
        code, out = self.run_check(self.rec("- frontend list page\n- evidence: runs/screenshots-s7/ (2 shots + transcript)"), "--strict")
        self.assertEqual(code, 0, out)

    def test_d02_missing_screenshot_dir_in_the_record_body_is_an_error(self):
        code, out = self.run_check(self.rec("- frontend list page\n- evidence: runs/screenshots-nope/"), "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("not found", out)


class CloseScopeTest(Base):
    """Close checks goal-card uniqueness and every slice, not only the latest."""

    def closed(self, *parts):
        return head("close", "已收口") + "".join(parts)

    def two_slices(self, s1_record=True, s1_verdict="pass"):
        g2a = dict(GATE2, slice_id="S1")
        g2b = dict(GATE2, slice_id="S2")
        body = self.closed(fence("goal-card", GOAL), fence("gate1", GATE1), fence("gate2", g2a))
        if s1_record:
            body += fence("gate2-record", record(slice_id="S1"))
        body += fence("gate3", dict(GATE3, slice_id="S1", verdict=s1_verdict))
        body += fence("gate2", g2b) + fence("gate2-record", record(slice_id="S2")) + fence("gate3", dict(GATE3, slice_id="S2"))
        return body

    def test_two_green_slices_pass_close(self):
        code, out = self.run_check(self.two_slices(), "--phase")
        self.assertEqual(code, 0, out)

    def test_duplicate_goal_card_blocks_strict_close(self):
        body = self.two_slices().replace(fence("goal-card", GOAL), fence("goal-card", GOAL) + fence("goal-card", dict(GOAL, goal="g2")), 1)
        code, out = self.run_check(body, "--phase")
        self.assertEqual(code, 1, out)
        self.assertIn("exactly one goal-card", out)

    def test_historical_slice_without_receipt_blocks_close(self):
        code, out = self.run_check(self.two_slices(s1_record=False), "--phase")
        self.assertEqual(code, 1, out)
        self.assertIn("slice S1 has a gate2 card but no gate2-record", out)

    def test_historical_slice_gate3_fail_blocks_close(self):
        code, out = self.run_check(self.two_slices(s1_verdict="fail"), "--phase")
        self.assertEqual(code, 1, out)
        self.assertIn("slice S1 latest gate3 verdict is fail", out)


    def test_slice_filter_keeps_historical_receipts_at_close(self):
        for sid in ("S1", "S2"):
            code, out = self.run_check(self.two_slices(), "--phase", "--slice", sid)
            self.assertEqual(code, 0, out)

    def test_historical_slice_without_gate3_blocks_close(self):
        body = self.two_slices().replace(fence("gate3", dict(GATE3, slice_id="S1", verdict="pass")), "", 1)
        code, out = self.run_check(body, "--phase")
        self.assertEqual(code, 1, out)
        self.assertIn("slice S1 has no gate3 verdict card", out)

    def test_historical_slice_gate3_without_coordinate_or_gear_blocks_close(self):
        full_s1 = fence("gate3", dict(GATE3, slice_id="S1", verdict="pass"))
        for partial in ({"slice_id": "S1", "verdict": "pass", "gear": "parameter tuning"},
                        {"slice_id": "S1", "verdict": "pass", "coordinate": COORD}):
            code, out = self.run_check(self.two_slices().replace(full_s1, fence("gate3", partial), 1), "--phase")
            self.assertEqual(code, 1, out)
            self.assertIn("slice S1 gate3 verdict needs gear", out)

    def test_historical_docs_shortcut_may_omit_gate3_at_close(self):
        r1 = record(slice_id="S1")
        r1["receipt"]["testify"] = {"status": "n/a", "reason": "docs only"}
        body = self.two_slices().replace(fence("gate3", dict(GATE3, slice_id="S1", verdict="pass")), "", 1)
        body = body.replace(fence("gate2-record", record(slice_id="S1")), fence("gate2-record", r1), 1)
        body = body.replace(fence("goal-card", GOAL), fence("goal-card", dict(GOAL, work_kind="docs")), 1)
        code, out = self.run_check(body, "--phase")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
