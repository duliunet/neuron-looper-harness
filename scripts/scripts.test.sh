#!/usr/bin/env bash
# scripts.test.sh — regression cases for helper scripts that have no suite of their own
# (lint-family.sh, gitfacts.py, git-report.sh). Builds throwaway fixtures under mktemp only.
# Exit: 0 all cases pass · 1 a case failed
if [ -z "${SCRIPTS_TEST_INNER:-}" ]; then
  SCRIPTS_TEST_INNER=1 exec timeout 120 bash "$0" "$@"
fi
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORKDIR=$(mktemp -d)
trap 'rm -rf "$WORKDIR"' EXIT
FAIL=0

record() { # record <name> <ok 0|1> <detail>
  if [ "$2" -eq 0 ]; then
    echo "  [OK]   $1"
  else
    echo "  [FAIL] $1"
    printf '%s\n' "$3" | sed 's/^/    /' | tail -20
    FAIL=$((FAIL + 1))
  fi
}
has() { grep -qF -- "$2" <<<"$1"; }

# --- lint-family: a failing genome is reported and the run continues ---
SK="$WORKDIR/skills"
mkdir -p "$SK"
cp -r "$ROOT"/skills/neuron-looper-* "$SK/"
for p in aaa bbb; do mkdir -p "$SK/$p-looper-milestone/references"; done
genome() { # genome <root/grown cell>
  printf '%s\n' '基因闸门: 硬' '' \
    '| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |' \
    '|---|---|---|---|---|---|---|---|---|---|' \
    "| T01 | 请求时限 | 超时失败。 | 计时 | 按 RPC | user:test | confirmed | 约束 | $1 |  |"
}
genome 乱 > "$SK/aaa-looper-milestone/references/aaa.genome.md"
genome 根 > "$SK/bbb-looper-milestone/references/bbb.genome.md"
rc=0; out=$(bash "$SK/neuron-looper-initialize/scripts/lint-family.sh" "$SK" 2>&1) || rc=$?
ok=1; has "$out" "[FAIL] aaa-looper-milestone" && has "$out" "[OK]   bbb-looper-milestone" && has "$out" "Summary: FAIL=1" && ok=0
record "lint-family reports a failing genome and keeps going" "$ok" "rc=$rc"$'\n'"$out"

if [ "$FAIL" -gt 0 ]; then
  echo "scripts.test: FAIL ($FAIL case(s))"
  exit 1
fi
echo "scripts.test: PASS"
