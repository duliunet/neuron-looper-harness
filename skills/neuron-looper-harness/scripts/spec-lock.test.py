#!/usr/bin/env python3
"""spec-lock.test.py — self-test for spec-lock.py (Python 3.8+ stdlib, any OS).

Run: python3 spec-lock.test.py   (exit 0 = all checks pass). One throwaway workspace in a temp
directory; the checks run in name order and build on each other's state, like a session would:
acquire / duplicate / stale / force / heartbeat / release / status / gc / prune / owner resolution.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "spec-lock.py")
SESSION_VARS = ("OPENCODE_SESSION_ID", "NEURON_LOOPER_SESSION")


class SpecLockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="spec-lock-test.")
        cls.docs = os.path.join(cls.root, ".vscode", "docs")
        cls.lock_a = os.path.join(cls.docs, "demo", ".spec-locks", "spec-a.json")
        cls.lock_b = os.path.join(cls.docs, "demo", ".spec-locks", "spec-b.json")
        for rel in ("demo/spec-a.md", "demo/spec-b.md", "other/spec-c.md"):
            path = os.path.join(cls.docs, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# spec\n")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)

    def run_lock(self, *args, env=None):
        base = {k: v for k, v in os.environ.items() if k not in SESSION_VARS}
        base.update(env or {})
        return subprocess.run([sys.executable, SCRIPT] + list(args), cwd=self.root, env=base,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace", timeout=30)

    def ok(self, *args, env=None):
        proc = self.run_lock(*args, env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout

    def code(self, *args, env=None):
        return self.run_lock(*args, env=env).returncode

    def lock(self, path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def expire(self, path):
        data = self.lock(path)
        data["expiresAt"] = 1
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(data, separators=(",", ":")) + "\n")

    def spec(self, rel):
        return os.path.join(self.docs, *rel.split("/"))

    def test_01_acquire_writes_every_field(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_1", "--ttl", "60")
        lock = self.lock(self.lock_a)
        self.assertEqual(lock["owner"], "ses_1")
        self.assertEqual(lock["prefix"], "demo")
        self.assertEqual(os.path.realpath(lock["specPath"]), os.path.realpath(self.spec("demo/spec-a.md")))
        self.assertGreater(lock["expiresAt"], lock["updatedAt"])
        self.assertIsInstance(lock["pid"], int)
        self.assertTrue(lock["host"])

    def test_02_duplicate_is_refused(self):
        self.assertEqual(self.code("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_2"), 3)
        self.assertEqual(self.lock(self.lock_a)["owner"], "ses_1")

    def test_03_same_owner_renews(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_1")
        self.assertEqual(self.lock(self.lock_a)["owner"], "ses_1")

    def test_04_expired_lock_is_taken_over(self):
        self.expire(self.lock_a)
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_2")
        self.assertEqual(self.lock(self.lock_a)["owner"], "ses_2")

    def test_05_force_takes_over(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_3", "--force")
        self.assertEqual(self.lock(self.lock_a)["owner"], "ses_3")

    def test_06_heartbeat_keeps_the_lease(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_3", "--ttl", "120")
        before = self.lock(self.lock_a)["expiresAt"]
        time.sleep(0.05)
        self.ok("heartbeat", ".vscode/docs/demo/spec-a.md", "--owner", "ses_3")
        lock = self.lock(self.lock_a)
        self.assertGreater(lock["expiresAt"], before)
        self.assertTrue(110000 <= lock["expiresAt"] - lock["updatedAt"] <= 130000)

    def test_07_other_owner_cannot_renew_or_release(self):
        self.assertEqual(self.code("heartbeat", ".vscode/docs/demo/spec-a.md", "--owner", "ses_9"), 3)
        self.assertEqual(self.code("release", ".vscode/docs/demo/spec-a.md", "--owner", "ses_9"), 3)
        self.assertTrue(os.path.isfile(self.lock_a))

    def test_08_owner_resolution_order(self):
        spec_b = ".vscode/docs/demo/spec-b.md"
        self.ok("acquire", spec_b, env={"OPENCODE_SESSION_ID": "env_ses"})
        self.assertEqual(self.lock(self.lock_b)["owner"], "env_ses")
        self.ok("acquire", spec_b, "--force", env={"NEURON_LOOPER_SESSION": "alt_ses"})
        self.assertEqual(self.lock(self.lock_b)["owner"], "alt_ses")
        both = {"OPENCODE_SESSION_ID": "env_ses", "NEURON_LOOPER_SESSION": "alt_ses"}
        self.ok("acquire", spec_b, "--force", env=both)
        self.assertEqual(self.lock(self.lock_b)["owner"], "alt_ses")
        self.ok("acquire", spec_b, "--owner", "explicit", "--force", env=both)
        self.assertEqual(self.lock(self.lock_b)["owner"], "explicit")

    def test_09_status_states_and_prefix_filter(self):
        self.expire(self.lock_a)
        self.ok("acquire", ".vscode/docs/other/spec-c.md", "--owner", "ses_c", "--ttl", "60")
        status = self.ok("status", "--json")
        for needle in ('"state":"active"', '"state":"expired"', "spec-a.json", "spec-c.json"):
            self.assertIn(needle, status)
        json.loads(status)
        filtered = self.ok("status", "--prefix", "other", "--json")
        self.assertIn("spec-c.json", filtered)
        self.assertNotIn("spec-a.json", filtered)

    def test_10_gc_removes_only_expired(self):
        self.ok("gc")
        self.assertFalse(os.path.exists(self.lock_a))
        self.assertTrue(os.path.isfile(self.lock_b))
        self.assertTrue(os.path.isfile(os.path.join(self.docs, "other", ".spec-locks", "spec-c.json")))

    def test_10b_prune_aliases_gc(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_prune", "--ttl", "1")
        time.sleep(1.3)
        self.ok("prune")
        self.assertFalse(os.path.exists(self.lock_a))
        self.assertTrue(os.path.isfile(self.lock_b))

    def test_11_release_then_missing_lock(self):
        self.ok("release", ".vscode/docs/demo/spec-b.md", "--owner", "explicit")
        self.assertFalse(os.path.exists(self.lock_b))
        self.assertEqual(self.code("release", ".vscode/docs/demo/spec-b.md", "--owner", "explicit"), 4)

    def test_12_force_release_and_missing_spec(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_x", "--ttl", "60")
        self.ok("release", ".vscode/docs/demo/spec-a.md", "--owner", "someone_else", "--force")
        self.assertFalse(os.path.exists(self.lock_a))
        self.assertEqual(self.code("acquire", ".vscode/docs/demo/absent.md", "--owner", "ses_x"), 1)

    def test_13_ttl_is_validated(self):
        for bad in ("abc", "0", "060", "604801", "9223372036854775807", "99999999999999999999"):
            self.assertEqual(self.code("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_t", "--ttl", bad), 1, bad)
            self.assertFalse(os.path.exists(self.lock_a), bad)
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "ses_t", "--ttl", "604800")
        self.assertEqual(self.code("heartbeat", ".vscode/docs/demo/spec-a.md", "--owner", "ses_t", "--ttl", "abc"), 1)
        self.ok("release", ".vscode/docs/demo/spec-a.md", "--owner", "ses_t")

    def test_14_owner_must_be_json_safe(self):
        for bad in ('a"b', "a\\b", "a\tb"):
            self.assertEqual(self.code("acquire", ".vscode/docs/demo/spec-a.md", "--owner", bad), 1, repr(bad))
            self.assertFalse(os.path.exists(self.lock_a), repr(bad))
        self.ok("acquire", ".vscode/docs/demo/spec-a.md")  # default owner host:pid
        self.ok("release", ".vscode/docs/demo/spec-a.md", "--force")

    def test_15_nested_locks_are_listed_and_collected(self):
        os.makedirs(self.spec("demo/sub"), exist_ok=True)
        with open(self.spec("demo/sub/spec-n.md"), "w", encoding="utf-8") as fh:
            fh.write("# nested\n")
        self.ok("acquire", ".vscode/docs/demo/sub/spec-n.md", "--owner", "ses_n", "--ttl", "1")
        self.assertIn("spec-n.md", self.ok("status"))
        time.sleep(1.3)
        self.assertIn("REMOVED", self.ok("gc"))
        self.assertFalse(os.path.exists(os.path.join(self.docs, "demo", "sub", ".spec-locks", "spec-n.json")))

    @unittest.skipIf(os.name == "nt", "file names cannot hold a tab on Windows")
    def test_16_control_character_path_is_refused(self):
        name = "spec-\tt.md"
        with open(self.spec("demo/" + name), "w", encoding="utf-8") as fh:
            fh.write("# tab\n")
        self.assertEqual(self.code("acquire", ".vscode/docs/demo/" + name, "--owner", "ses_cc"), 1)

    def test_17_gc_keeps_json_that_is_not_a_lock(self):
        notes = self.spec("demo/notes/my.spec-locks.json")
        hand = self.spec("demo/.spec-locks/hand-made.json")
        for path in (notes, hand):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('{"expiresAt": 1}\n')
        self.ok("gc")
        self.assertTrue(os.path.isfile(notes))
        self.assertTrue(os.path.isfile(hand))


class SpecLockEdgeTest(unittest.TestCase):
    """Independent edge cases, each in a fresh workspace (not part of the chain above)."""
    run_lock, ok, code, lock, expire, spec = (SpecLockTest.run_lock, SpecLockTest.ok, SpecLockTest.code,
                                              SpecLockTest.lock, SpecLockTest.expire, SpecLockTest.spec)

    def setUp(self):
        SpecLockTest.setUpClass.__func__(type(self))

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_missing_option_value_is_a_usage_error(self):
        for args in (("status", "--prefix"), ("status", "--docs"), ("gc", "--docs"),
                     ("acquire", ".vscode/docs/demo/spec-a.md", "--owner"),
                     ("acquire", ".vscode/docs/demo/spec-a.md", "--ttl"),
                     ("heartbeat", ".vscode/docs/demo/spec-a.md", "--ttl")):
            proc = self.run_lock(*args)
            self.assertEqual(proc.returncode, 2, args)
            self.assertIn("missing value for", proc.stdout + proc.stderr, args)

    def test_missing_docs_dir_is_an_error(self):
        for command in ("status", "gc"):
            proc = self.run_lock(command, "--docs", "nope")
            self.assertEqual(proc.returncode, 1, command)
            self.assertIn("FAIL: docs directory not found: nope", proc.stderr, command)
            self.assertNotIn("no locks", proc.stdout + proc.stderr)
            self.assertNotIn("nothing to collect", proc.stdout + proc.stderr)

    def test_gc_prefix_keeps_other_prefixes(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "a", "--ttl", "60")
        self.ok("acquire", ".vscode/docs/other/spec-c.md", "--owner", "c", "--ttl", "60")
        lock_c = os.path.join(self.docs, "other", ".spec-locks", "spec-c.json")
        self.expire(self.lock_a)
        self.expire(lock_c)
        self.ok("gc", "--prefix", "other")
        self.assertFalse(os.path.exists(lock_c))
        self.assertTrue(os.path.isfile(self.lock_a))

    def test_huge_ttl_fails_cleanly(self):
        proc = self.run_lock("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "t", "--ttl", "9" * 5000)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("FAIL: --ttl must be at most", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertFalse(os.path.exists(self.lock_a))

    def test_prefix_with_a_control_character_stays_valid_json(self):
        self.ok("acquire", ".vscode/docs/demo/spec-a.md", "--owner", "p", "--prefix", "a\tb")
        self.assertEqual(self.lock(self.lock_a)["prefix"], "a\tb")
        status = json.loads(self.ok("status", "--json"))
        self.assertEqual(status["locks"][0]["lock"]["prefix"], "a\tb")


if __name__ == "__main__":
    unittest.main(verbosity=1)
