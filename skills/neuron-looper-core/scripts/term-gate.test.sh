#!/usr/bin/env bash
# term-gate.test.sh — bilingual heading / status / config aliases.
# Exit: 0 all cases pass · 1 a case failed
if [ -z "${TERM_GATE_TEST_INNER:-}" ]; then
  TERM_GATE_TEST_INNER=1 exec timeout 60 "$BASH" "$0" "$@"
fi
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
GATE="$ROOT/skills/neuron-looper-core/scripts/term-gate.sh"
[ -f "$GATE" ] || { echo "missing $GATE" >&2; exit 1; }

WORKDIR=$(mktemp -d)
trap 'rm -rf "$WORKDIR"' EXIT
FAIL=0

record() {
  local name="$1" rc="$2" want="$3" out="$4"
  local last
  last=$(printf '%s\n' "$out" | tail -1)
  if [ "$rc" -eq "$want" ]; then
    echo "  [OK]   $name ($last)"
  else
    echo "  [FAIL] $name (exit $rc, want $want): $last"
    printf '%s\n' "$out" | sed 's/^/    /' | tail -20
    FAIL=$((FAIL + 1))
  fi
}

has_item() { # has_item <name> <fixed text> <output> : the output must contain the text
  if grep -qF -- "$2" <<<"$3"; then echo "  [OK]   $1"; else echo "  [FAIL] $1 (missing: $2)"; printf '%s\n' "$3" | sed 's/^/    /' | tail -10; FAIL=$((FAIL + 1)); fi
}

# --- Chinese genome + Chinese spec ---
mkdir -p "$WORKDIR/zh"
cat > "$WORKDIR/zh/demo.genome.md" << 'EOF'
基因闸门: 宽限
根词上限: 12
名称上限: 8

## 词表

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | 类别 | 根/长 | 父词 | 旧称 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时后失败且不重试。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | 做法 | n/a | confirmed | 约束 | 根 |  |  |

## 候选与不收

| 候选名 | 一句话来由 | 出处 | 状态 | 记录 |
|---|---|---|---|---|

## 已扫描的 spec

- spec-zh.md @ 2026-01-01

## 专有名词

| 名称 | 指什么 |
|---|---|
EOF

cat > "$WORKDIR/zh/spec-zh.md" << 'EOF'
## ▶ 状态头

- 状态: 施工中

## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时后失败且不重试。例：调用方墙钟。 | 在调用方计时 | 按 RPC 设定 | user:test | confirmed |

## 做法

依据：请求时限

按请求时限失败。

## 开发计划

| 功能模块 | 依据术语 |
|---|---|
| 截止 | 请求时限 |
EOF

out=$(bash "$GATE" "$WORKDIR/zh/demo.genome.md" --spec "$WORKDIR/zh/spec-zh.md" --spec-dir "$WORKDIR/zh" 2>&1) || rc=$?
rc=${rc:-0}
record "chinese genome + spec PASS" "$rc" 0 "$out"

# --- English genome + English spec (canonical headings) ---
mkdir -p "$WORKDIR/en"
cat > "$WORKDIR/en/demo.genome.md" << 'EOF'
Genome gate: grace
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | Approach | n/a | confirmed | constraint | root |  |  |

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|

## Scanned specs

- spec-en.md @ 2026-01-01

## Proper nouns

| Name | What it refers to |
|---|---|
| Deadline | wall-clock limit for a request |
EOF

cat > "$WORKDIR/en/spec-en.md" << 'EOF'
## ▶ State head

- Status: construction

## Terms & definitions

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | confirmed |

## Approach

Basis: Deadline

Honor the request deadline.

## Development plan

| Feature module | Basis terms |
|---|---|
| cutoff | Deadline |
EOF

rc=0
out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "$WORKDIR/en/spec-en.md" --spec-dir "$WORKDIR/en" 2>&1) || rc=$?
record "english genome + spec PASS" "$rc" 0 "$out"

# --- pending / 待问 both counted ---
cat > "$WORKDIR/en/demo.genome.md" << 'EOF'
Genome gate: grace
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | Approach | n/a | confirmed | constraint | root |  |  |

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|
| spare idea | example | chat | pending |  |

## Scanned specs

- spec-en.md @ 2026-01-01

## Proper nouns

| Name | What it refers to |
|---|---|
| Deadline | wall-clock limit for a request |
EOF

rc=0
out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "$WORKDIR/en/spec-en.md" --spec-dir "$WORKDIR/en" 2>&1) || rc=$?
record "english pending warns, still PASS" "$rc" 0 "$out"
if ! grep -q 'pending' <<<"$out"; then
  echo "  [FAIL] english pending did not appear in the warning"
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   english pending warning present"
fi

# --- reconfirm status is recognized ---
cat > "$WORKDIR/en/demo.genome.md" << 'EOF'
Genome gate: grace
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | Approach | n/a | reconfirm | constraint | root |  |  |

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|

## Scanned specs

- spec-en.md @ 2026-01-01

## Proper nouns

| Name | What it refers to |
|---|---|
| Deadline | wall-clock limit for a request |
EOF

rc=0
out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "$WORKDIR/en/spec-en.md" --spec-dir "$WORKDIR/en" 2>&1) || rc=$?
record "english reconfirm warns, still PASS" "$rc" 0 "$out"
if ! grep -q 'reconfirm' <<<"$out"; then
  echo "  [FAIL] english reconfirm did not appear in the warning"
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   english reconfirm warning present"
fi

# --- English spec missing Basis line fails #11 ---
cat > "$WORKDIR/en/spec-bad.md" << 'EOF'
## ▶ State head

- Status: construction

## Terms & definitions

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | confirmed |

## Approach

Honor the request deadline.

## Development plan

| Feature module | Basis terms |
|---|---|
| cutoff | Deadline |
EOF

# restore a clean confirmed genome for the fail case
cat > "$WORKDIR/en/demo.genome.md" << 'EOF'
Genome gate: hard
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail and do not retry after the wall-clock limit. Example: measured at the caller. | timed at the caller | set per RPC | user:test | Approach | n/a | confirmed | constraint | root |  |  |

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|

## Scanned specs

- spec-bad.md @ 2026-01-01

## Proper nouns

| Name | What it refers to |
|---|---|
| Deadline | wall-clock limit for a request |
EOF

rc=0
out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "$WORKDIR/en/spec-bad.md" 2>&1) || rc=$?
record "english spec missing Basis line FAIL" "$rc" 1 "$out"

# --- #13 propagation sees through a symlinked table or directory ---
G="$WORKDIR/git"; mkdir -p "$G/repo/real" "$G/repo/inst" "$G/outside"
cat > "$G/repo/real/demo.genome.md" << 'EOF'
基因闸门: 硬

| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时失败。 | 计时 | 按 RPC | user:test | confirmed | 约束 | 根 |  |
| T02 | 重试次数 | 最多重试。 | 计数 | 3 | user:test | confirmed | 约束 | 长 | T01 |
EOF
ln -s ../real/demo.genome.md "$G/repo/inst/demo.genome.md"
ln -s "$G/repo/real" "$G/outside/linked"
git -C "$G/repo" init -q
git -C "$G/repo" -c user.email=t@t -c user.name=t add -A
git -C "$G/repo" -c user.email=t@t -c user.name=t commit -qm base
sed -i 's/超时失败。/超时即失败。/' "$G/repo/real/demo.genome.md"
for p in "$G/repo/real/demo.genome.md" "$G/repo/inst/demo.genome.md" "$G/outside/linked/demo.genome.md"; do
  rc=0; out=$(bash "$GATE" "$p" 2>&1) || rc=$?
  record "#13 propagation via ${p#"$G"/}" "$rc" 1 "$out"
  has_item "#13 reported via ${p#"$G"/}" '[FAIL #13]' "$out"
done
rc=0; out=$(bash "$GATE" "$G/repo/real/demo.genome.md" --base no-such-rev 2>&1) || rc=$?
record "#13 unknown --base is a usage error" "$rc" 2 "$out"

# --- #2 gate mode survives trailing blanks and CRLF; an unknown value warns ---
C="$WORKDIR/cfg"; mkdir -p "$C"
cfg_genome() { # cfg_genome <gate line>
  printf '%s\n' "$1" '' \
    '| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |' \
    '|---|---|---|---|---|---|---|---|---|---|' \
    '| T01 | 请求时限 | 超时失败。 | 计时 | 按 RPC | user:test | confirmed | 约束 | 乱 |  |'
}
cfg_genome '基因闸门: 宽限 ' > "$C/space.genome.md"
cfg_genome '基因闸门: 宽限' | sed 's/$/\r/' > "$C/crlf.genome.md"
for f in space crlf; do
  rc=0; out=$(bash "$GATE" "$C/$f.genome.md" 2>&1) || rc=$?
  record "#2 grace mode with $f" "$rc" 0 "$out"
done
cfg_genome '基因闸门: 宽松' > "$C/odd.genome.md"
rc=0; out=$(bash "$GATE" "$C/odd.genome.md" 2>&1) || rc=$?
record "#2 unknown gate value falls back to hard" "$rc" 1 "$out"
if grep -q '无法识别' <<<"$out"; then echo "  [OK]   #2 unknown gate value warns"; else echo "  [FAIL] #2 unknown gate value did not warn"; FAIL=$((FAIL + 1)); fi

# --- #3 headings and plan tables inside code fences are not spec structure ---
cp "$WORKDIR/zh/demo.genome.md" "$C/demo.genome.md"
sed -i 's/spec-zh.md @/spec-fence.md @/' "$C/demo.genome.md"
cp "$WORKDIR/zh/spec-zh.md" "$C/spec-fence.md"
printf '%s\n' '' '```bash' '## not a heading, a shell comment' '| 功能模块 | 别的列 |' '```' '' '````md' '```' '## still inside the outer fence' '````' >> "$C/spec-fence.md"
rc=0; out=$(bash "$GATE" "$C/demo.genome.md" --spec "$C/spec-fence.md" 2>&1) || rc=$?
record "#3 fenced heading / table ignored" "$rc" 0 "$out"
if grep -qE 'not a heading|still inside' <<<"$out"; then echo "  [FAIL] #3 a fenced line was read as a heading"; FAIL=$((FAIL + 1)); else echo "  [OK]   #3 no fenced line read as a heading"; fi
printf '%s\n' '' '```' '## swallowed' >> "$C/spec-fence.md"
rc=0; out=$(bash "$GATE" "$C/demo.genome.md" --spec "$C/spec-fence.md" 2>&1) || rc=$?
record "#3 unclosed fence still PASS" "$rc" 0 "$out"
if grep -q '没闭合的代码围栏' <<<"$out"; then echo "  [OK]   #3 unclosed fence warns"; else echo "  [FAIL] #3 unclosed fence did not warn"; FAIL=$((FAIL + 1)); fi

# --- #9 an option without its value is a usage error (exit 2) ---
for opt in --spec --spec-dir --code-root --base --impact; do
  rc=0; out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" "$opt" 2>&1) || rc=$?
  record "#9 $opt without a value" "$rc" 2 "$out"
done
rc=0; out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "" 2>&1) || rc=$?
record "#9 --spec with an empty value" "$rc" 2 "$out"

# --- specs are agent-to-agent: IDs in spec prose are fine (hard mode), a retired ID still fails ---
cp "$WORKDIR/en/spec-en.md" "$WORKDIR/en/spec-ids.md"
printf '%s\n' '' 'Implements T01 at the caller.' >> "$WORKDIR/en/spec-ids.md"
sed -i 's/^Basis: Deadline$/Basis: T01/' "$WORKDIR/en/spec-ids.md"
rc=0; out=$(bash "$GATE" "$WORKDIR/en/demo.genome.md" --spec "$WORKDIR/en/spec-ids.md" 2>&1) || rc=$?
record "IDs in spec prose and basis lines PASS" "$rc" 0 "$out"
sed 's/| confirmed | constraint | root |/| retired | constraint | root |/' "$WORKDIR/en/demo.genome.md" > "$WORKDIR/en/retired.genome.md"
rc=0; out=$(bash "$GATE" "$WORKDIR/en/retired.genome.md" --spec "$WORKDIR/en/spec-ids.md" 2>&1) || rc=$?
record "a retired ID in a spec still FAILs #14" "$rc" 1 "$out"
has_item "retired ID reported as #14" '[FAIL #14]' "$out"

# --- round 2: basis lines must cite a live row (M1) ---
E="$WORKDIR/r2"; mkdir -p "$E"
cp "$WORKDIR/en/demo.genome.md" "$E/demo.genome.md"
sed -i 's/^- spec-bad.md @/- spec-r2.md @/' "$E/demo.genome.md"
sed 's/^Basis: Deadline$/Basis: T99/' "$WORKDIR/en/spec-en.md" > "$E/spec-r2.md"
rc=0; out=$(bash "$GATE" "$E/demo.genome.md" --spec "$E/spec-r2.md" 2>&1) || rc=$?
record "M1 basis citing a missing ID FAILs" "$rc" 1 "$out"
has_item "M1 missing ID reported as #11" '[FAIL #11]' "$out"

# --- round 2: fence edges (M2) and an unclosed fence fails in hard mode (S4) ---
{ cat "$WORKDIR/en/spec-en.md"; printf '%s\n' '' '```inline``` code at the start of a line' '' '## Later' 'no basis line here'; } > "$E/spec-r2.md"
rc=0; out=$(bash "$GATE" "$E/demo.genome.md" --spec "$E/spec-r2.md" 2>&1) || rc=$?
record "M2 inline triple backticks do not open a fence" "$rc" 1 "$out"
has_item "M2 section after inline code still checked" 'Later' "$out"
{ cat "$WORKDIR/en/spec-en.md"; printf '%s\n' '' '```md' '    ```' '## inside the fence' '```'; } > "$E/spec-r2.md"
rc=0; out=$(bash "$GATE" "$E/demo.genome.md" --spec "$E/spec-r2.md" 2>&1) || rc=$?
record "M2 a 4-space-indented fence line does not close the fence" "$rc" 0 "$out"
{ cat "$WORKDIR/en/spec-en.md"; printf '%s\n' '' '```' '## swallowed'; } > "$E/spec-r2.md"
rc=0; out=$(bash "$GATE" "$E/demo.genome.md" --spec "$E/spec-r2.md" 2>&1) || rc=$?
record "S4 unclosed fence FAILs in hard mode" "$rc" 1 "$out"
has_item "S4 unclosed fence reported as #11" '没闭合的代码围栏' "$out"

# --- round 2: every ID line is scanned, not only the first 80 (S1) ---
{ sed 's/^- spec-r2.md @/- spec-long.md @/' "$E/demo.genome.md"
  echo '| T02 | Old cap | An earlier limit. Example: none. | n/a | n/a | user:test | none | n/a | retired | constraint | root |  |  |'; } > "$E/long.genome.md"
{ cat "$WORKDIR/en/spec-en.md"; echo; for i in $(seq 1 90); do echo "line $i follows T01"; done; echo 'still uses T02'; } > "$E/spec-long.md"
rc=0; out=$(bash "$GATE" "$E/long.genome.md" --spec "$E/spec-long.md" 2>&1) || rc=$?
record "S1 a retired ID after 90 ID lines FAILs #14" "$rc" 1 "$out"
has_item "S1 retired ID reported as #14" '[FAIL #14]' "$out"

# --- round 2: nits ---
rc=0; out=$(MODE_ODD=leaked bash "$GATE" "$E/demo.genome.md" 2>&1) || rc=$?
if grep -q '无法识别' <<<"$out"; then echo "  [FAIL] MODE_ODD from the environment leaks into the gate"; FAIL=$((FAIL + 1)); else echo "  [OK]   MODE_ODD from the environment is ignored"; fi
rc=0; out=$(bash "$GATE" "$E/demo.genome.md" --base HEAD 2>&1) || rc=$?
has_item "--base on a table outside git warns" '不在 git 仓库里' "$out"
NB="$WORKDIR/nobash"; mkdir -p "$NB"
for c in timeout grep awk sed realpath git tr find sort head cut paste dirname basename cat; do ln -s "$(command -v "$c")" "$NB/$c"; done
rc=0; out=$(PATH="$NB" "$BASH" "$GATE" "$E/demo.genome.md" 2>&1) || rc=$?
record "the gate re-runs itself with the same bash (\$BASH), not PATH bash" "$rc" 0 "$out"


if [ "$FAIL" -gt 0 ]; then
  echo "term-gate.test: FAIL ($FAIL case(s))"
  exit 1
fi
echo "term-gate.test: PASS"
