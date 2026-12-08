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
        self.assertEqual(self.run_check(body, "--strict")[0], 0)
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
GATE3 = {"verdict": "pass", "gear": "slice", "coordinate": COORD}


def full(phase, *, goal=GOAL, g1=GATE1, g2=GATE2, rec=True, g3=GATE3, status="施工中", align="OK"):
    body = head(phase, status, align)
    for kind, obj in (("goal-card", goal), ("gate1", g1), ("gate2", g2), ("gate3", g3)):
        if obj is not None:
            body += fence(kind, obj)
    if rec:
        body += fence("gate2-record", record())
    return body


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


if __name__ == "__main__":
    unittest.main()
