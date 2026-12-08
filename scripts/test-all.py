#!/usr/bin/env python3
"""test-all.py — run every suite in this repository (Python 3.8+ stdlib, any OS).

Usage: python3 scripts/test-all.py
Runs, in order: the opencode-context plugin's `node --test`, term-gate.test.py, spec-lock.test.py, receipt-check.test.py and workspace-hygiene.test.py,
each under a time limit. A suite whose interpreter is not installed (no `node`) is skipped and named
in the last line: the scripts are optional helpers. Exit: 0 green · 1 a suite failed or timed out.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
SUITES = [
    ("opencode-context", [shutil.which("node"), "--test"], os.path.join(SKILLS, "neuron-looper-harness", "assets", "opencode-context"), 300),
    ("term-gate", [sys.executable, os.path.join(SKILLS, "neuron-looper-core", "scripts", "term-gate.test.py")], ROOT, 300),
    ("spec-lock", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "spec-lock.test.py")], ROOT, 120),
    ("receipt-check", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "receipt-check.test.py")], ROOT, 120),
    ("workspace-hygiene", [sys.executable, os.path.join(SKILLS, "neuron-looper-harness", "scripts", "workspace-hygiene.test.py")], ROOT, 120),
]


def main():
    skipped = []
    for name, cmd, cwd, limit in SUITES:
        print("== %s ==" % name, flush=True)
        if not cmd[0]:  # shutil.which found nothing (it also finds node.cmd on Windows)
            print("SKIP: %s (interpreter not found)" % name)
            skipped.append(name)
            continue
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
    print("OK: all suites passed" + (" (skipped: %s)" % ", ".join(skipped) if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
