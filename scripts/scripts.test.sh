#!/usr/bin/env bash
# scripts.test.sh — regression cases for helper scripts that have no suite of their own
# (lint-family.sh, open-mr.sh, gitfacts.py, git-report.sh, session-audit.py). Builds throwaway fixtures under mktemp only.
# Exit: 0 all cases pass · 1 a case failed
if [ -z "${SCRIPTS_TEST_INNER:-}" ]; then
  SCRIPTS_TEST_INNER=1 exec timeout 120 "$BASH" "$0" "$@"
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
ok=1; [ "$rc" -eq 1 ] && has "$out" "[FAIL] aaa-looper-milestone" && has "$out" "[OK]   bbb-looper-milestone" && has "$out" "Summary: FAIL=1" && ok=0
record "lint-family reports a failing genome and keeps going" "$ok" "rc=$rc"$'\n'"$out"

# --- open-mr: an issue URL keeps its whole project path (group/sub/repo) ---
# The GitLab API is a file:// tree, so no network and no token are used.
M="$WORKDIR/mr"
mkdir -p "$M/api/projects/group/sub/repo/issues"
echo '{"web_url":"https://gl.example/group/sub/repo/-/issues/5"}' > "$M/api/projects/group/sub/repo/issues/5"
echo "desc" > "$M/desc.md"
rc=0; out=$(cd "$M" && GL_API="file://$M/api" GITLAB_TOKEN=x \
  bash "$ROOT/skills/neuron-looper-gitlab/scripts/open-mr.sh" 22 feat main https://gl.example/group/sub/repo/-/issues/5 desc.md --dry-run 2>&1) || rc=$?
ok=1; [ "$rc" -eq 0 ] && has "$out" "issue=https://gl.example/group/sub/repo/-/issues/5" && ok=0
record "open-mr resolves a subgroup issue URL" "$ok" "rc=$rc"$'\n'"$out"
rc=0; out=$(cd "$M" && GL_API="file://$M/api" GITLAB_TOKEN=x \
  bash "$ROOT/skills/neuron-looper-gitlab/scripts/open-mr.sh" 22 feat main ftp://odd/issues/5 desc.md --dry-run 2>&1) || rc=$?
ok=1; [ "$rc" -eq 2 ] && has "$out" "BLOCKED" && ok=0
record "open-mr blocks an issue URL it cannot parse" "$ok" "rc=$rc"$'\n'"$out"

# --- gitfacts added-lines: non-ASCII file names stay readable ---
R="$WORKDIR/repo"
mkdir -p "$R"
git -C "$R" init -q
printf 'a\n' > "$R/中文.md"
git -C "$R" add -A
git -C "$R" -c user.email=t@t -c user.name=t commit -qm base
printf 'a\nnew\n' > "$R/中文.md"
rc=0; out=$(env -u GIT_CONFIG_PARAMETERS -u GIT_CONFIG_COUNT GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 \
  python3 "$ROOT/skills/neuron-looper-harness/scripts/gitfacts.py" added-lines HEAD "$R" 2>&1) || rc=$?
ok=1; [ "$rc" -eq 0 ] && [ "$out" = $'中文.md\t+new' ] && ok=0
record "gitfacts added-lines keeps a Chinese file name" "$ok" "$out"

# --- gitfacts added-lines: an added line starting with "++ " is content, not a file header ---
printf 'a\nnew\n++ b/fake.txt\nafter\n' > "$R/中文.md"
rc=0; out=$(python3 "$ROOT/skills/neuron-looper-harness/scripts/gitfacts.py" added-lines HEAD "$R" 2>&1) || rc=$?
ok=1; [ "$rc" -eq 0 ] && [ "$out" = $'中文.md\t+new\n中文.md\t+++ b/fake.txt\n中文.md\t+after' ] && ok=0
record "gitfacts added-lines keeps '++ ' content in its own file" "$ok" "$out"

# --- git-report: without python3 it says SKIP instead of reporting zero repositories ---
B="$WORKDIR/bin"
mkdir -p "$B"
for c in git dirname; do ln -s "$(command -v "$c")" "$B/$c"; done
rc=0; out=$(PATH="$B" "$BASH" "$ROOT/skills/neuron-looper-harness/scripts/git-report.sh" "$WORKDIR" 2>&1) || rc=$?
ok=1; [ "$rc" -eq 0 ] && has "$out" "SKIP git-report" && ! has "$out" "# summary" && ok=0
record "git-report without python3 reports SKIP" "$ok" "rc=$rc"$'\n'"$out"

# --- session-audit: a parent_id loop ends, and each loop node warns once ---
D="$WORKDIR/oc.db"
python3 - "$D" <<'PY'
import json, sqlite3, sys
db = sqlite3.connect(sys.argv[1])
db.execute('create table session_v2 (id text, parent_id text)')
db.execute('create table session_message (session_id text, seq int, type text, time_created int, data text)')
db.executemany('insert into session_v2 values (?, ?)', [('a', 'a'), ('b', 'c'), ('c', 'b')])
msg = json.dumps({'content': [{'type': 'text', 'text': 'hello'}]})
db.executemany('insert into session_message values (?, ?, ?, ?, ?)',
               [(s, i, 'assistant', 4102444800000 + i, msg) for s in 'aabbc' for i in (1, 2)])
db.commit()
PY
rc=0; out=$(timeout 20 python3 "$ROOT/skills/neuron-looper-harness/scripts/session-audit.py" --db "$D" 2>&1) || rc=$?
warns=$(grep -c 'parent_id loop' <<<"$out" || true)
ok=1; [ "$rc" -eq 0 ] && [ "$warns" -ge 1 ] && [ -z "$(grep 'parent_id loop' <<<"$out" | sort | uniq -d)" ] && ok=0
record "session-audit ends a parent_id loop and warns once per node" "$ok" "rc=$rc warns=$warns"$'\n'"$out"

if [ "$FAIL" -gt 0 ]; then
  echo "scripts.test: FAIL ($FAIL case(s))"
  exit 1
fi
echo "scripts.test: PASS"
