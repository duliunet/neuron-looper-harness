#!/usr/bin/env python3
"""test-all.py — run every suite in this repository (Python 3.8+ stdlib, any OS).

Usage: python3 scripts/test-all.py
Runs term-gate, spec-lock, receipt-check, workspace-hygiene and testcase-runner
in order. The runner's execution tests require POSIX and Bash.
Exits 1 if a suite cannot start, fails or times out, otherwise 0.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
SUITES = [
    ("term-gate", [sys.executable, os.path.join(SKILLS, "neuron-looper-core", "scripts", "term-gate.test.py")], ROOT, 300),
    ("spec-lock", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "spec-lock.test.py")], ROOT, 120),
    ("receipt-check", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "receipt-check.test.py")], ROOT, 120),
    ("workspace-hygiene", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "workspace-hygiene.test.py")], ROOT, 120),
    ("testcase-runner", [sys.executable, os.path.join(SKILLS, "neuron-looper-initialize", "references", "skeleton", "testcase-runner.test.py")], ROOT, 120),
]


def main():
    for name, cmd, cwd, limit in SUITES:
        print("== %s ==" % name, flush=True)
        try:
            code = subprocess.run(cmd, cwd=cwd, timeout=limit).returncode
        except FileNotFoundError:
            print("FAIL: %s could not start (%s not found)" % (name, cmd[0]), file=sys.stderr)
            return 1
        except subprocess.TimeoutExpired:
            print("FAIL: %s timed out after %ds" % (name, limit), file=sys.stderr)
            return 1
        if code != 0:
            print("FAIL: %s exited %d" % (name, code), file=sys.stderr)
            return 1
    print("OK: all suites passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
