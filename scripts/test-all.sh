#!/usr/bin/env bash
# test-all.sh — run every JS suite, spec-lock / term-gate / helper-script tests, family lint and shell syntax check in this repository.
#
# Usage: scripts/test-all.sh
# Exit: 0 green · 1 a suite or syntax check failed
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)

echo "== goal-cron =="
(cd "$root/skills/neuron-looper-harness/assets/goal-cron" && node --test)

echo "== spec-lock =="
bash "$root/skills/neuron-looper-harness/scripts/spec-lock.test.sh"

echo "== term-gate =="
bash "$root/skills/neuron-looper-core/scripts/term-gate.test.sh"

echo "== helper scripts =="
bash "$root/scripts/scripts.test.sh"

echo "== family lint =="
bash "$root/skills/neuron-looper-initialize/scripts/lint-family.sh" "$root/skills"

echo "== shell syntax =="
for file in "$root"/skills/*/scripts/*.sh; do
	[ -f "$file" ] || continue
	bash -n "$file"
done

echo "OK: all suites and shell syntax checks passed"
