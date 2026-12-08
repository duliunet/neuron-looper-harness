#!/usr/bin/env python3
"""workspace-hygiene.test.py — regression cases for workspace-hygiene.py (Python 3.8+ stdlib, any OS).

Run: python3 workspace-hygiene.test.py   (exit 0 = all cases pass). Fixtures live in temp directories only.
Linux verified; Windows and macOS are unverified in this batch (see the milestone spec).
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("workspace_hygiene", os.path.join(HERE, "workspace-hygiene.py"))
HYGIENE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HYGIENE)
HAS_GIT = shutil.which("git") is not None

LEDGER = """# Worktree ledger

| path | branch | purpose | spec | owner | created | cleanup |
|---|---|---|---|---|---|---|
| wt/one | feat/one | A/B baseline | spec-a.md | ses_1 | 2026-01-01 | open |
| /abs/two | feat/two | review | spec-b.md | ses_2 | 2026-01-02 | closed (2026-01-03) |
"""


class WorkspaceHygiene(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def git(self, cwd, *args):
        subprocess.run(["git", "-C", cwd] + list(args), check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=60)

    def test_parse_ledger_relative_and_absolute_paths(self):
        self.write(".vscode/docs/worktrees.md", LEDGER)
        rows, path = HYGIENE.parse_ledger(self.dir)
        self.assertTrue(path.endswith("worktrees.md"))
        self.assertEqual(len(rows), 2)
        relative = os.path.realpath(os.path.join(self.dir, "wt", "one"))
        self.assertEqual(rows[relative]["branch"], "feat/one")
        self.assertEqual(rows["/abs/two"]["cleanup"], "closed (2026-01-03)")

    def test_parse_ledger_absent_is_empty(self):
        rows, path = HYGIENE.parse_ledger(self.dir)
        self.assertEqual(rows, {})
        self.assertTrue(path.endswith(".vscode/docs/worktrees.md"))

    def test_stale_rows_skip_closed_history(self):
        ledger = {
            "/live/open": {"branch": "a", "cleanup": "open"},
            "/gone/open": {"branch": "b", "cleanup": ""},
            "/gone/closed": {"branch": "c", "cleanup": "closed (2026-01-01)"},
        }
        stale = HYGIENE.stale_ledger_rows(ledger, {"/live/open"})
        self.assertEqual([row["path"] for row in stale], ["/gone/open"])

    def test_owns_dir_matches_direct_and_child_marker(self):
        direct = os.path.join(self.dir, "purpose", "ses_1234")
        child = os.path.join(self.dir, "other", "ses_1234")
        os.makedirs(direct)
        os.makedirs(child)
        with os.scandir(os.path.dirname(direct)) as it:
            direct_entry = next(e for e in it if e.path == direct)
        with os.scandir(self.dir) as it:
            child_entry = next(e for e in it if e.path == os.path.dirname(child))
        self.assertTrue(HYGIENE.owns_dir(direct_entry, "ses_1234-owner"))
        self.assertTrue(HYGIENE.owns_dir(child_entry, "ses_1234-owner"))
        self.assertFalse(HYGIENE.owns_dir(child_entry, "ses_9999-owner"))

    def test_session_id_prefers_neuron_looper_session(self):
        self.assertEqual(HYGIENE.default_session({"NEURON_LOOPER_SESSION": "n", "OPENCODE_SESSION_ID": "o"}), "n")
        self.assertEqual(HYGIENE.default_session({"OPENCODE_SESSION_ID": "o"}), "o")
        self.assertEqual(HYGIENE.default_session({}), "")

    def test_redact_path_replaces_only_the_home_prefix(self):
        self.assertEqual(HYGIENE.redact_path("/home/u/x", "/home/u"), "~/x")
        self.assertEqual(HYGIENE.redact_path("/home/u", "/home/u"), "~")
        self.assertEqual(HYGIENE.redact_path("/tmp/x", "/home/u"), "/tmp/x")

    def test_ledger_owner_falls_back_when_no_session(self):
        ledger = {os.path.realpath("/tmp/purpose/wt"): {"owner": "ses_owner"}}
        self.assertEqual(HYGIENE.ledger_owner("/tmp/purpose", ledger), "ses_owner")
        self.assertEqual(HYGIENE.ledger_owner("/tmp/other", ledger), "")

    def test_owns_dir_does_not_match_a_substring(self):
        path = os.path.join(self.dir, "tmp", "test-case-upload")
        os.makedirs(path)
        with os.scandir(os.path.dirname(path)) as it:
            entry = next(e for e in it if e.path == path)
        self.assertFalse(HYGIENE.owns_dir(entry, "test-owner"))

    def test_find_repos_scans_up_to_three_levels(self):
        shallow = os.path.join(self.dir, "a")
        deep = os.path.join(self.dir, "b", "c")
        os.makedirs(os.path.join(shallow, ".git"))
        os.makedirs(os.path.join(deep, ".git"))
        repos = HYGIENE.find_repos(self.dir, {})
        real = {os.path.realpath(path) for path in repos}
        self.assertIn(os.path.realpath(shallow), real)
        self.assertIn(os.path.realpath(deep), real)

    @unittest.skipUnless(HAS_GIT, "git unavailable")
    def test_worktrees_marks_the_main_checkout_first(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo)
        self.git(repo, "init", "-q")
        self.git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "base")
        linked = os.path.join(self.dir, "linked")
        self.git(repo, "worktree", "add", "-q", "-b", "feat", linked)
        found = HYGIENE.worktrees(repo)
        self.assertGreaterEqual(len(found), 2)
        self.assertEqual(found[0]["main"], True)
        self.assertEqual(os.path.realpath(found[0]["repo_root"]), os.path.realpath(repo))
        linked_row = next(w for w in found if os.path.realpath(w["path"]) == os.path.realpath(linked))
        self.assertEqual(linked_row["main"], False)
        self.assertEqual(linked_row["branch"], "feat")


if __name__ == "__main__":
    unittest.main(verbosity=1)
