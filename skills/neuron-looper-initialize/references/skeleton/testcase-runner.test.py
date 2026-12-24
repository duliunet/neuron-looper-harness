#!/usr/bin/env python3
"""Tests for the testcase runner template with disposable cases and a fake app."""
import datetime
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from email.message import Message
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import Mock, call, patch

RUNNER = Path(__file__).resolve().with_name("testcase-runner.py")


def check(expr, expect, layer="sys"):
    return {"layer": layer, "expr": expr, "expect": expect}


def offline_open(request, timeout):
    if request.full_url == "http://offline.invalid/timeout":
        raise socket.timeout("socket timed out")
    if request.full_url == "http://offline.invalid/metrics":
        response = io.BytesIO(b'{"flag":true,"value":"inf"}')
        response.headers = Message()
        response.code = 422  # Older HTTP errors expose code without status.
        return response
    if request.full_url == "http://offline.invalid/get":
        assert request.get_method() == "GET" and request.get_header("X-label") == "from-env"
        body, status = b'{"label":"from-env"}', 201
    else:
        assert request.full_url == "http://offline.invalid/System/Test"
        assert request.get_method() == "POST" and request.get_header("Content-type") == "application/json"
        assert json.loads(request.data) == {"key": "from-env"}
        body, status = request.data, 200
    response = io.BytesIO(body)
    response.headers = Message()
    response.status = status
    return response


def load_runner():
    spec = importlib.util.spec_from_file_location("runner", RUNNER)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    return runner


def offline_main():
    """Patch only the unavailable boundary inside a disposable CLI process."""
    runner = load_runner()
    if "--launch-app" in sys.argv:
        with patch.object(runner, "free_port", return_value=42001):
            sys.exit(runner.main())
    with patch("urllib.request.OpenerDirector.open", side_effect=offline_open):
        sys.exit(runner.main())


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(201)
        self.end_headers()
        self.wfile.write(json.dumps({"label": self.headers.get("X-Label")}).encode())

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


class BoundaryTest(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "requires POSIX signals")
    def test_termination_wins_over_alarm_while_busy(self):
        runner = load_runner()
        resources = runner.Resources.__new__(runner.Resources)
        resources.pending = None
        for sig in (signal.SIGINT, signal.SIGTERM):
            for order in ((sig, signal.SIGALRM), (signal.SIGALRM, sig)):
                with self.subTest(order=order):
                    with self.assertRaises(SystemExit) as stopped, resources.critical():
                        for incoming in order:
                            resources.interrupt(incoming, None)
                    self.assertEqual(stopped.exception.code, 128 + sig)
                    self.assertIsNone(resources.pending)

    def test_cleanup_missing_work_and_failed_retry(self):
        runner = load_runner()
        resources = runner.Resources.__new__(runner.Resources)
        resources.groups, resources.pending = [], None
        with tempfile.TemporaryDirectory() as tmp, patch("sys.stderr", new_callable=io.StringIO) as err:
            resources.work = Path(tmp) / "missing"
            resources.cleanup()
            self.assertEqual(err.getvalue(), "")
            resources.work = Path(tmp)
            with patch("shutil.rmtree", side_effect=[PermissionError(), OSError("still locked")]) as remove:
                resources.cleanup()
            self.assertIsNone(resources.work)
            self.assertEqual(remove.call_count, 2)
            self.assertIn("WARN", err.getvalue())
            self.assertIn("still locked", err.getvalue())

    @unittest.skipUnless(os.name == "posix", "requires POSIX process groups")
    def test_group_signals_before_reaping_and_bounded_wait(self):
        runner = load_runner()
        proc = Mock(pid=123, returncode=None)
        with patch.object(runner, "CAN_PEEK_EXIT", True), patch.object(runner, "exited", return_value=True), \
                patch("os.killpg") as kill, patch("os.waitpid", return_value=(0, 0)) as wait, \
                patch("time.monotonic", side_effect=[0, 0.1, 3]), patch("time.sleep"), \
                patch("sys.stderr", new_callable=io.StringIO) as err:
            proc.poll.side_effect = lambda: 0 if kill.call_count == 2 else self.fail("reaped before KILL")
            runner.stop_group(proc)
            self.assertEqual(kill.call_args_list, [call(123, signal.SIGTERM), call(123, signal.SIGKILL),
                                                   call(123, signal.SIGKILL)])
            wait.assert_called_once_with(-123, os.WNOHANG)
            self.assertIn("WARN", err.getvalue())
            proc.returncode = 0
            runner.stop_group(proc)
            self.assertEqual(kill.call_count, 3)

    def test_reserved_port_and_leftover_warnings(self):
        runner = load_runner()
        with patch("sys.argv", ["runner", "--run", "--all"]):
            defaults = runner.parse_args()
        with patch("sys.argv", ["runner", "--run", "--all", "--launch-app", "app", "--app-bin", "example",
                                "--exclude-port", "41001", "--exclude-port", "41002",
                                "--watch-process", "worker", "--watch-process", "helper"]):
            args = runner.parse_args()
        with patch("socket.socket") as factory:
            sock = factory.return_value.__enter__.return_value
            sock.getsockname.side_effect = [("127.0.0.1", port) for port in (41001, 41001, 41002, 42001)]
            self.assertEqual(runner.free_port(defaults.exclude_port), 41001)
            self.assertEqual(runner.free_port(args.exclude_port), 42001)
        with patch("subprocess.run") as listing, patch("sys.stderr", new_callable=io.StringIO) as err:
            runner.warn_leftovers(defaults.watch_process)
            listing.assert_not_called()
            listing.return_value.stdout = "  \n\n 123 worker\n 234 helper\n 345 other\n"
            runner.warn_leftovers(args.watch_process)
            self.assertIn("123 worker", err.getvalue())
            self.assertIn("234 helper", err.getvalue())
            self.assertNotIn("345 other", err.getvalue())

    def test_row_counts(self):
        runner = load_runner()
        for sample in ("rows=12", "12 rows", "12 行"):
            self.assertEqual(dict(runner.numeric_fields(sample, "shell.stdout", True)), {"shell.stdout.rows": 12})

    def test_numeric_limits(self):
        runner = load_runner()
        for got in (False, True, float("inf"), float("-inf"), float("nan"), "inf"):
            for op in (">", ">=", "<", "<="):
                self.assertFalse(runner.matches(got, op + "0"))
        self.assertFalse(runner.matches(1, "<" + "9" * 400))
        self.assertEqual(dict(runner.numeric_fields({"small": "12", "big": "9" * 2000})), {"small": 12})
        limit = 10 ** runner.MAX_INTEGER_DIGITS
        for sign in (-1, 1):
            last = sign * (limit - 1)
            self.assertEqual(dict(runner.numeric_fields({"ok": last, "big": sign * limit})), {"ok": last})


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "runner requires POSIX and Bash")
class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cases = self.root / "cases"
        self.runs = self.root / "runs"
        self.env = dict(os.environ, TMPDIR=str(self.root), NO_PROXY="*", no_proxy="*", LABEL="from-env")

    def write(self, name="example", **changes):
        path = self.cases / (name + ".case.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        case = {"name": "example", "domain": "local", "level": "unit", "status": "draft",
                "requires": [], "steps": [{"do": "shell", "command": "printf ok"}],
                "asserts": [check("shell.stdout", "ok")]}
        case.update(changes)
        path.write_text(json.dumps(case), encoding="utf-8")
        return path

    def command(self, *args, offline=False):
        if "--run" in args and "--version" not in args:
            args += ("--version", "test")
        entry = ["-c", 'import runpy, sys; runpy.run_path(sys.argv.pop(1))["offline_main"]()',
                 Path(__file__).resolve()] if offline else [RUNNER]
        return [sys.executable, "-B", *entry, "--runs-dir", self.runs, "--cases-dir", self.cases, *args]

    def cli(self, *args, success=True, offline=False):
        result = subprocess.run(self.command(*args, offline=offline), cwd=self.root, env=self.env, text=True,
                                capture_output=True, timeout=10)
        output = result.stdout + result.stderr
        self.assertNotIn("Traceback", output)
        self.assertEqual(result.returncode == 0, success, output)
        return output

    def history(self):
        lines = (self.runs / "testcase-history.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines]

    def test_generated_layouts(self):
        for name, base in (("plain", "skills"), ("editor", ".vscode/skills")):
            with self.subTest(base=base):
                project = self.root / name
                skill = project / base / "demo-testcase"
                script = skill / "scripts" / "run-case.py"
                script.parent.mkdir(parents=True)
                shutil.copyfile(RUNNER, script)
                self.cases = skill / "scenarios"
                self.runs = project / "runs" / "testcase"
                self.write("local/example")
                result = subprocess.run([sys.executable, "-B", script, "--run", "--all", "--version", "test"],
                                        cwd=self.root, env=self.env, text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                entry, = self.history()
                self.assertEqual(entry["path"], "local/example.case.json")

    def test_launch_requires_relative_binary(self):
        path = self.write()
        for options in ([], ["--app-bin", self.root / "bad"], ["--app-bin", "../bad"]):
            with self.subTest(options=options):
                self.assertIn("--app-bin", self.cli("--run", path, "--launch-app", "app", *options, success=False))
        self.assertFalse(self.runs.exists())

    def test_run_archive_and_baseline(self):
        path = self.write(id="inventory", metrics={"cache": {"hits": 7}, "enabled": True},
                          steps=[{"do": "shell", "command": "echo 42"}],
                          asserts=[check("shell.stdout", ">=1"), check("shell.returncode", 0)])
        self.cli("--run", path, "--dry-run")
        self.assertFalse(self.runs.exists())
        output = self.cli("--run", path, "--version", "build-42")
        folder, = (p for p in self.runs.glob("testcase-*") if p.is_dir())
        entry, = self.history()
        self.assertEqual(Path(entry["run"]["report"]), folder / "report.md")
        self.assertEqual(Path(entry["run"]["snapshot"]), folder / "snapshot.json")
        snapshot = json.loads((folder / "snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["version"], "build-42")
        self.assertEqual(snapshot["verdict"], "green")
        self.assertEqual(datetime.datetime.fromisoformat(snapshot["timestamp"]).utcoffset(),
                         datetime.timedelta(hours=8))
        case, = snapshot["cases"]
        self.assertEqual((case["id"], case["path"], case["verdict"]), ("inventory", path.name, "green"))
        self.assertEqual(case["durationMs"], entry["durationMs"])
        self.assertGreaterEqual(snapshot["durationMs"], case["durationMs"])
        self.assertEqual(case["metrics"], {"cache.hits": 7, "shell.stdout": 42, "shell.returncode": 0})
        self.assertEqual(case["asserts"], "asserts.json")
        self.assertTrue((folder / case["asserts"]).is_file())
        report = (folder / "report.md").read_text(encoding="utf-8")
        self.assertTrue(report.startswith("# Testcase run report"))
        for text in (report, output):
            self.assertIn("baseline", text)
            self.assertIn("no previous run", text)

    def test_second_run_report_and_verdict_changes(self):
        for name, expected in (("inventory", "rows=12"), ("search", "rows=6")):
            self.write(name, id=name, metrics={"shell.stdout.rows": 99},
                       steps=[{"do": "shell", "command": 'printf "%s" "$STATS"'}],
                       asserts=[check("shell.stdout", "contains:" + expected)])
        for stats in ("rows=12 cache_hits=4 rpc_calls=3", "rows=6 cache_hits=5 rpc_calls=6"):
            output = self.cli("--run", "--all", "--param", f"STATS={stats}", success=False)
        self.assertIn("New passes", output)
        self.assertIn("New failures", output)
        self.assertIn("Δ", output)
        self.assertEqual(sum(p.is_dir() for p in self.runs.glob("testcase-*")), 2)
        first, _, second, last = self.history()
        folder = Path(second["asserts"]).parent
        self.assertEqual(folder, Path(last["asserts"]).parent)
        self.assertEqual(len(list(folder.glob("asserts-*.json"))), 2)
        snapshot = json.loads((folder / "snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["cases"][0]["metrics"], {"shell.stdout.rows": 6, "shell.stdout.cache_hits": 5,
                                                           "shell.stdout.rpc_calls": 6, "metrics.shell.stdout.rows": 99})
        report = (folder / "report.md").read_text(encoding="utf-8")
        self.assertRegex(report, r"New passes.*search")
        self.assertRegex(report, r"New failures.*regressions.*inventory")
        self.assertRegex(report, r"Total duration.*\| \d+ \| \d+ \| [+-]?\d+ \| (?:[+-]?\d+\.\d+%|n/a) \|")
        self.assertIn("shell.stdout.rows | 12 | 6 | -6 | -50.00% |", report)
        details = report.split("## 4. Assertion details")[1]
        self.assertIn("rows=6", details)
        self.assertIn("rows=12", details)
        previous = Path(first["asserts"]).parent
        diff = self.cli("--diff")
        self.assertIn("shell.stdout.cache_hits | 4 | 5 | +1 | +25.00% |", diff)
        self.assertIn("shell.stdout.rpc_calls | 3 | 6 | +3 | +100.00% |", diff)
        self.assertIn(diff.strip(), report)
        self.assertEqual(self.cli("--diff", previous, folder / "snapshot.json"), diff)
        self.assertEqual(self.cli("--diff", folder), diff)
        self.assertEqual(len(self.history()), 4)
        self.cli("--run", "--all", "--param", "STATS=unavailable", success=False)
        latest = Path(self.history()[-2]["run"]["snapshot"])
        metrics = json.loads(latest.read_text(encoding="utf-8"))["cases"][0]["metrics"]
        self.assertEqual(metrics, {"metrics.shell.stdout.rows": 99})
        self.assertIn("metrics.shell.stdout.rows | 99 | 99 | 0 | 0.00% |", self.cli("--diff"))

    def test_empty_selection_index_does_not_count_as_a_case(self):
        path = self.write()
        self.cli("--diff", success=False)
        self.cli("--run", "--trusted", success=False)
        entry, = self.history()
        self.assertEqual(set(entry), {"run"})
        self.assertEqual(entry["run"]["verdict"], "red")
        self.assertTrue(Path(entry["run"]["report"]).is_file())
        self.assertIn("consecutive_green=1", self.cli("--run", path))

    def test_diff_snapshot_order_and_exact_deltas_without_history(self):
        # Folder names and creation order both disagree with the start timestamps.
        for i in (3, 2, 1):
            folder = self.runs / f"testcase-{4-i}"
            folder.mkdir(parents=True)
            case = {"id": "same", "path": "a.case.json", "durationMs": i * 10, "verdict": "green",
                    "asserts": "asserts-a.json", "errors": [], "metrics": {"cache": 0 if i == 2 else 7}}
            other = dict(case, path=f"b{i}.case.json", asserts="asserts-b.json")
            snapshot = {"timestamp": f"2000-01-01T00:00:00.00000{i}+08:00", "version": "test",
                        "durationMs": i * 50, "verdict": "green", "cases": [case, other], "errors": [],
                        "metrics": {"rpc": i / 10, f"stat{i}": i}}
            (folder / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
        diff = self.cli("--diff")
        self.assertIn("| 100 | 150 | +50 | +50.00% |", diff)
        self.assertIn("| 20 | 30 | +10 | +50.00% |", diff)
        self.assertIn("| 0.2 | 0.3 | +0.1 | +50.00% |", diff)
        self.assertIn("| 0 | 7 | +7 | n/a |", diff)
        self.assertRegex(diff, r"Added cases.*b3\.case")
        self.assertRegex(diff, r"Removed cases.*b2\.case")
        self.assertRegex(diff, r"stat2.*n/a")
        self.assertRegex(diff, r"stat3.*n/a")
        self.assertNotIn("stat1", diff)
        older = self.cli("--diff", self.runs / "testcase-2" / "snapshot.json")
        self.assertIn("| 50 | 100 | +50 | +100.00% |", older)
        self.assertFalse((self.runs / "testcase-history.jsonl").exists())

    def test_explicit_diff_large_decimals_and_duplicate_case_keys(self):
        previous, current = self.runs / "older", self.runs / "newer"
        case = {"id": "one", "path": "a.case.json", "verdict": "green", "durationMs": 1}
        snapshot = {"timestamp": "2000-01-01T00:00:00+08:00", "version": "test", "durationMs": 2,
                    "verdict": "green", "cases": [case], "metrics": {"bytes": "NUMBER"}}
        for folder, literal, fraction in ((previous, "9007199254740992.0", "9007199254740992.1"),
                                          (current, "9007199254740993.0", "9007199254740992.2")):
            folder.mkdir(parents=True)
            snapshot["metrics"]["fraction"] = fraction
            # Preserve the decimal literals without converting them to binary floats.
            data = json.dumps(snapshot).replace('"NUMBER"', literal)
            (folder / "snapshot.json").write_text(data, encoding="utf-8")
        diff = self.cli("--diff", previous, current)
        self.assertRegex(diff, r"bytes .*9007199254740992.*9007199254740993.*\| \+1(?:\.0)? \|")
        self.assertIn("fraction | 9007199254740992.1 | 9007199254740992.2 | +0.1 |", diff)
        snapshot["cases"].append(case)
        snapshot["metrics"] = {}
        (current / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
        self.assertIn("invalid snapshot", self.cli("--diff", previous, current, success=False))

    def test_list(self):
        self.write("sub/a", domain="alpha")
        self.write("sub/b", domain="beta", id="custom", status="trusted")
        output = self.cli("--list")
        self.assertRegex(output, r"alpha.*a\.case.*draft.*consecutive_green=0")
        self.assertRegex(output, r"beta.*custom.*trusted.*consecutive_green=0")
        self.assertIn("coverage", output.lower())
        self.assertFalse((self.runs / "testcase-history.jsonl").exists())

    def test_validate_multiple_cases_read_only(self):
        paths = [self.write("nested/" + status, status=status) for status in load_runner().STATES]
        before = [p.read_bytes() for p in paths]
        self.cli("--validate", *paths)
        self.cli("--validate")
        self.assertFalse(self.runs.exists())
        self.assertEqual([p.read_bytes() for p in paths], before)

    def test_validation(self):
        self.cli("--validate", self.write(steps=[{"do": "ssh", "command": 'cat "${SOURCE}"'}]))
        for changes in ({"status": "green"}, {"level": "smoke"}, {"requires": {}}, {"domain": ""},
                        {"metrics": []}, {"metrics": None}, {"steps": "oops"},
                        {"asserts": [check("ui.button", "ok", "ui")]}):
            with self.subTest(changes=changes):
                self.cli("--validate", self.write(**changes), success=False)
        for source in ("$DIR/home/test", "${DIR}/Users/test", "$DIR/sample.csv", "${DIR}/sample.csv"):
            self.cli("--validate", self.write(steps=[{"do": "shell", "command": "cat " + source}]))
        for source in ("/run/media/test/input.csv", "/home/test/input.csv", "/Users/test/input.csv",
                       r"C:\Users\test\input.csv", "d:/tmp/input.csv"):
            with self.subTest(source=source):
                self.cli("--validate", self.write(steps=[{"do": "ssh", "command": "cat " + source}]),
                         success=False)

    def test_blank_version_rejected_before_archive(self):
        path = self.write()
        for version in ("", "  \t"):
            self.assertIn("--version", self.cli("--run", path, "--version", version, success=False))
        self.assertFalse(self.runs.exists())

    def test_real_path_preferred_over_earlier_alias(self):
        path = self.write("z-real")
        alias = self.cases / "a-alias.case.json"
        alias.symlink_to(path)
        output = self.cli("--list")
        self.assertIn(f"local {path.stem} draft", output)
        self.assertNotIn(alias.stem, output)
        self.assertIn("local=1", output)

    def test_duplicate_paths_and_same_id_errors(self):
        for name in ("a", "b"):
            path = self.write(name, id="same", steps=[{"do": "unknown"}])
        (self.cases / "alias.case.json").symlink_to(path)
        self.assertIn("Validated 1/1", self.cli("--validate", path, path))
        self.cli("--run", "--all", success=False)
        first, second = self.history()
        self.assertEqual({first["path"], second["path"]}, {"a.case.json", "b.case.json"})
        report = Path(first["run"]["report"]).read_text(encoding="utf-8")
        for entry in (first, second):
            self.assertIn(f"same ({entry['path']}) · ValueError", report)
        self.cli("--diff", first["run"]["snapshot"])

    def test_http_code_fallback_and_invalid_numeric_comparisons(self):
        path = self.write(steps=[{"do": "http", "url": "http://offline.invalid/metrics"}],
                          asserts=[check("http.status", 422), check("http.json.flag", ">=1"),
                                   check("http.json.value", ">0")])
        self.cli("--run", path, offline=True, success=False)
        entry, = self.history()
        rows = json.loads(Path(entry["asserts"]).read_text(encoding="utf-8"))
        self.assertEqual([row["pass"] for row in rows], [True, False, False])
        self.assertEqual([row["got"] for row in rows], [422, True, "inf"])

    def test_step_timeouts_still_evaluate_assertions(self):
        for step, message in (({"do": "shell", "command": "sleep 2", "timeoutS": 0.05}, "shell step"),
                              ({"do": "http", "url": "http://offline.invalid/timeout"}, "socket timed out")):
            with self.subTest(step=step):
                path = self.write(steps=[{"do": "shell", "command": "printf ok"}, step],
                                  asserts=[check("shell.stdout", "ok"), check("ui.button", "ok", "ui")])
                output = self.cli("--run", path, offline=True, success=False)
                self.assertIn(message, output)
                rows = json.loads(Path(self.history()[-1]["asserts"]).read_text(encoding="utf-8"))
                self.assertTrue(rows[0]["pass"])
                self.assertIsNone(rows[1]["pass"])
                self.assertIn("skipped", rows[1]["got"])

    def test_case_deadline_preempts_step_timeout(self):
        path = self.write(timeoutMs=100, steps=[{"do": "shell", "command": "sleep 2", "timeoutS": 5}],
                          asserts=[check("shell.stdout", "ok"), check("ui.button", "ok", "ui")])
        self.assertIn("case timeoutMs exceeded", self.cli("--run", path, success=False))
        rows = json.loads(Path(self.history()[-1]["asserts"]).read_text(encoding="utf-8"))
        self.assertIs(rows[0]["pass"], False)
        self.assertIsNone(rows[1]["pass"])
        self.assertEqual(rows[1]["got"], load_runner().SKIPPED)

    def test_http_rpc_sqlite_shell_ssh(self):
        try:
            server = HTTPServer(("127.0.0.1", 0), Handler)
        except PermissionError as exc:
            self.skipTest(f"loopback HTTPServer prohibited: {exc}")
        self.addCleanup(server.server_close)
        worker = threading.Thread(target=server.serve_forever, args=(0.05,))
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        self.check_flow("http://127.0.0.1:%d" % server.server_port)

    def test_offline_http_rpc_sqlite_shell_ssh(self):
        self.check_flow("http://offline.invalid", offline=True)

    def check_flow(self, base, offline=False):
        db = self.root / "data #1.db"
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE data AS SELECT 7 AS value")
        conn.close()
        path = self.write(steps=[
            {"do": "http", "method": "GET", "url": "${BASE}/get", "headers": {"X-Label": "$LABEL"}},
            {"do": "rpc", "url": "$BASE/System/Test", "json": {"key": "${LABEL}"}},
            {"do": "sqlite", "path": "$DB", "query": "SELECT value FROM data"},
            {"do": "shell", "command": 'printf "%s" "$LABEL"'},
            {"do": "ssh", "command": 'printf "%s" "${LABEL:?}"', "timeoutS": 2},
            {"do": "ui", "action": "click", "anchor": "save"}],
            asserts=[check("http.status", 201, "api"), check("http.json.label", "from-env", "api"),
                     check("http.body", "nonEmpty", "api"), check("rpc.json.key", "from-env", "api"),
                     check("sqlite.rows.0.value", ">=7"), check("shell.stdout", "regex:^from-"),
                     check("ssh.stdout", "contains:env")])
        output = self.cli("--run", path, "--version", "v-test", "--param", "DB=" + str(db),
                          "--param", "BASE=" + base, offline=offline)
        self.assertIn("skipped (ui not driven)", output)
        row, = self.history()
        self.assertEqual(row["version"], "v-test")
        self.assertEqual(row["case_id"], path.stem)
        self.assertEqual(row["path"], path.name)
        self.assertEqual(row["verdict"], "green")
        self.assertEqual(datetime.datetime.fromisoformat(row["timestamp"]).utcoffset(),
                         datetime.timedelta(hours=8))
        report = Path(row["asserts"])
        self.assertEqual(report.name, "asserts.json")
        self.assertIn(self.runs, report.parents)
        rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(r["pass"] for r in rows))
        self.assertEqual(next(r for r in rows if r["expr"] == "sqlite.rows.0.value"),
                         {**check("sqlite.rows.0.value", ">=7"), "got": 7, "pass": True})

    def test_failed_assertion_and_quarantine(self):
        path = self.write(asserts=[check("shell.stdout", "wrong")])
        for _ in range(2):
            self.cli("--run", path, success=False)
        first, second = self.history()
        self.assertNotEqual(first["asserts"], second["asserts"])
        self.assertEqual(second["verdict"], "red")
        row, = json.loads(Path(second["asserts"]).read_text(encoding="utf-8"))
        self.assertFalse(row["pass"])
        self.assertEqual((row["got"], row["expect"]), ("ok", "wrong"))
        self.assertIn("suggest quarantined", self.cli("--list"))
        self.assertEqual(json.loads(path.read_text())["status"], "draft")

    def test_promotion_and_path_scoping(self):
        path = self.write("a/example", id="same")
        other = self.write("b/example", id="same")
        self.cli("--run", path)
        self.cli("--run", path, "--promote")
        self.cli("--run", other, "--promote")
        self.assertEqual(json.loads(path.read_text())["status"], "draft")
        self.assertEqual(json.loads(other.read_text())["status"], "draft")
        self.cli("--run", path, "--promote")
        self.assertEqual(json.loads(path.read_text())["status"], "trusted")
        self.assertIn("consecutive_green=3", self.cli("--list"))
        self.cli("--run", "--trusted")
        self.assertEqual([r["path"] for r in self.history()], ["a/example.case.json"] * 2 +
                         ["b/example.case.json", "a/example.case.json", "a/example.case.json"])

    def test_promote_from_history_only(self):
        path = self.write()
        for _ in range(3):
            self.cli("--run", path)
        self.assertEqual(json.loads(path.read_text())["status"], "draft")
        self.cli("--promote", path)
        self.assertEqual(json.loads(path.read_text())["status"], "trusted")
        self.assertEqual(len(self.history()), 3)

    def test_promotion_preserves_concurrent_retirement(self):
        path = self.write()
        self.cli("--run", path)
        self.cli("--run", path)
        retired = json.loads(path.read_text())
        retired["status"] = "retired"
        self.env.update(CASE_PATH=str(path), RETIRED=json.dumps(retired))
        self.write(steps=[{"do": "shell", "command": 'printf "%s" "$RETIRED" > "$CASE_PATH" && printf ok'}])
        self.cli("--run", path, "--promote", success=False)
        self.assertEqual(self.history()[-1]["verdict"], "green")
        self.assertEqual(json.loads(path.read_text()), retired)

    def test_history_write_failure_prevents_promotion(self):
        path = self.write()
        self.cli("--run", path)
        self.cli("--run", path)
        history = self.runs / "testcase-history.jsonl"
        self.env["CASE_HISTORY"] = str(history)
        command = 'mv "$CASE_HISTORY" "$CASE_HISTORY.saved" && mkdir "$CASE_HISTORY" && printf ok'
        self.write(steps=[{"do": "shell", "command": command}])
        self.cli("--run", path, "--promote", success=False)
        self.assertTrue(history.is_dir())
        self.assertEqual(json.loads(path.read_text())["status"], "draft")

    def test_red_resets_streak_and_protected_states_are_preserved(self):
        path = self.write()
        self.cli("--run", path)
        self.cli("--run", self.write(asserts=[check("shell.stdout", "no")]), success=False)
        self.write()
        for _ in range(2):
            self.cli("--run", path, "--promote")
        self.assertIn("consecutive_green=2", self.cli("--list"))
        self.assertEqual(json.loads(path.read_text())["status"], "draft")
        for status in ("quarantined", "retired"):
            self.write(status=status)
            self.cli("--run", path, "--promote")
            self.assertEqual(json.loads(path.read_text())["status"], status)

    def test_selection_and_unsupported_verb(self):
        self.write("a", domain="alpha")
        self.write("b", domain="beta", steps=[{"do": "shell", "command": "printf ok"}, {"do": "unknown"}])
        self.cli("--run", "--domain", "alpha")
        self.assertEqual(len(self.history()), 1)
        output = self.cli("--run", "--all", success=False)
        self.assertIn("unknown", output)
        self.assertEqual([r["verdict"] for r in self.history()], ["green", "green", "red"])

    def test_sqlite_read_only(self):
        db = self.root / "sample.db"
        conn = sqlite3.connect(db)
        self.addCleanup(conn.close)
        conn.execute("CREATE TABLE t (x)")
        self.env["DB"] = str(db)
        self.cli("--run", self.write(steps=[{"do": "sqlite", "path": "$DB", "query": "DROP TABLE t"}],
                                     asserts=[check("sqlite.rows", [])]), success=False)
        self.assertEqual(conn.execute("SELECT * FROM t").fetchall(), [])

    def test_no_false_green(self):
        for step, assertion in [
                ({"do": "shell", "command": "printf ok && exit 2"}, check("shell.stdout", "ok")),
                ({"do": "shell", "command": "sleep 2", "timeoutS": 0.1}, check("shell.stdout", "")),
                ({"do": "ui", "action": "click", "anchor": "foo"}, check("shell.stdout", None))]:
            with self.subTest(step=step):
                self.cli("--run", self.write(steps=[step], asserts=[assertion]), success=False)
                self.assertEqual(self.history()[-1]["verdict"], "red")

    def check_cleanup(self, interrupt=None, fail=False):
        offline = False
        try:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
        except PermissionError:
            offline = True
        app = self.root / "fake"
        fake = app / "bin" / "example"
        fake.parent.mkdir(parents=True)
        fake.write_text("""#!/usr/bin/env python3
import os, subprocess, sys
from pathlib import Path
port = int(os.environ["CASE_PORT"])
expected = ["--listen=%d" % port, "two words"] if os.environ.get("CUSTOM_ARGS") else ["--port", str(port)]
assert sys.argv[1:] == expected
assert port not in (41001, 41002) and os.environ["CASE_BASE_URL"] == "http://127.0.0.1:%d" % port
Path("locked").mkdir()
Path("locked/file").touch()
Path("locked").chmod(0o500)
Path(os.environ["APP_WORK"]).write_text(str(Path.cwd()))
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(15)"])
Path(os.environ["APP_TRACE"]).write_text(f"{os.getpid()} {child.pid}")
child.wait()
""", encoding="utf-8")
        fake.chmod(0o700)
        trace = self.root / "app.pids"
        shell_trace = self.root / "shell.pids"
        work_trace = self.root / "app.work"
        self.env.update(APP_TRACE=str(trace), SHELL_TRACE=str(shell_trace), APP_WORK=str(work_trace))
        command = """test "$CASE_BASE_URL" = "http://127.0.0.1:$CASE_PORT" || exit 1
for i in {1..100}; do
  if test -s "$APP_TRACE"; then break; fi
  sleep 0.02
done
sleep 15 </dev/null >/dev/null 2>&1 &
echo "$$ $!" > "$SHELL_TRACE"
printf ok
"""
        if interrupt:
            command += "wait"
        elif fail:
            command += "exit 1"
        path = self.write(steps=[{"do": "shell", "command": command}])
        options = ["--launch-app", app, "--app-bin", "bin/example", "--exclude-port", "41001",
                   "--exclude-port", "41002"]
        if interrupt:
            options.append('--app-args=--listen={port} "two words"')
        self.env["CUSTOM_ARGS"] = "yes" if interrupt else ""
        runner = subprocess.Popen(self.command("--run", path, *options, offline=offline),
                                  cwd=self.root, env=self.env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            if interrupt:
                deadline = time.monotonic() + 5
                while runner.poll() is None and time.monotonic() < deadline:
                    if all(p.exists() and len(p.read_text().split()) == 2 for p in (trace, shell_trace)):
                        self.assertTrue(Path(work_trace.read_text()).is_dir())
                        runner.send_signal(interrupt)
                        break
                    time.sleep(0.02)
            out, err = runner.communicate(timeout=5)
            self.assertEqual(runner.returncode, 128 + interrupt if interrupt else int(fail), out + err)
            if fail:
                row, = self.history()
                self.assertEqual(row["verdict"], "red")
                for artifact in (row["asserts"], row["run"]["report"], row["run"]["snapshot"]):
                    self.assertTrue(Path(artifact).is_file())
            self.assertNotIn("Traceback", err)
            work = Path(work_trace.read_text())
            self.assertEqual(work.parent, self.root.resolve())
            self.assertTrue(work.name.startswith(f"testcase-app-{runner.pid}-"))
            self.assertFalse(work.exists())
            for marker in (trace, shell_trace):
                self.assertTrue(marker.is_file(), out + err)
                pids = marker.read_text().split()
                self.assertEqual(len(pids), 2)
                for pid in pids:
                    with self.assertRaises(ProcessLookupError, msg="surviving pid " + pid):
                        os.kill(int(pid), 0)
        finally:
            if runner.poll() is None:
                runner.kill()
                runner.communicate()
            # Test-only fallback if cleanup regresses. Limit signals to our own groups.
            for marker in (trace, shell_trace):
                if not marker.is_file():
                    continue
                pids = [int(pid) for pid in marker.read_text().split()]
                for pid in pids:
                    try:
                        if os.getpgid(pid) == pids[0]:
                            os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass

    def test_sigterm_cleans_app_and_shell_groups(self):
        self.check_cleanup(signal.SIGTERM)

    def test_sigint_cleans_app_and_shell_groups(self):
        self.check_cleanup(signal.SIGINT)

    def test_failure_cleans_app_and_shell_groups(self):
        self.check_cleanup(fail=True)

    def test_success_cleans_app_and_shell_groups(self):
        self.check_cleanup()


if __name__ == "__main__":
    unittest.main()
