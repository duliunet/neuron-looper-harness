#!/usr/bin/env bash
# lint-family.sh — read-only hygiene check for the neuron-looper skill family.
# Checks:
#   1. SKILL.md line & approx-token budgets (bytes / 4) per read-budget-detail.md §6
#   2. Retired family skill names still referenced in live docs
#   3. Live references to the retired code-diff image renderer (diff-svg)
#   4. Backup (*.bak*) or orphaned retired directories under the skills root
#   5. Term tables (genome form) pass neuron-looper-core/scripts/term-gate.sh; old-format tables are reported as not upgraded
#   6. No live skill file asks for a cross-vendor review at term stage (v73)
#
# Usage: lint-family.sh [skills_root]
set -euo pipefail
[ "${BASH_VERSINFO[0]:-0}" -ge 4 ] || { echo "lint-family.sh needs bash 4+ (macOS: see README Prerequisites)" >&2; exit 2; }

SKILLS_ROOT="${1:-$(cd "$(dirname "$0")/../.." && pwd)}"
FAIL=0
WARN=0

echo "=== neuron-looper family lint: $SKILLS_ROOT ==="

echo "-- 1. SKILL.md budgets (warn-only; approx tokens = bytes / 4) --"
declare -A seen=()
for f in "$SKILLS_ROOT"/neuron-looper-*/SKILL.md "$SKILLS_ROOT"/*-looper-milestone/SKILL.md; do
  [ -f "$f" ] || continue
  dir="$(basename "$(dirname "$f")")"
  [ -n "${seen[$dir]:-}" ] && continue
  seen[$dir]=1
  lines="$(wc -l < "$f")"
  bytes="$(wc -c < "$f")"
  tok=$((bytes / 4))
  max_lines=120
  max_tok=2500
  kind="generic"
  if [ "$dir" = "neuron-looper-harness" ]; then
    max_tok=3500
    kind="harness-bare"
  elif [[ "$dir" == *-looper-milestone ]]; then
    max_lines=60
    max_tok=1200
    kind="instance"
  fi
  status="OK"
  if [ "$lines" -gt "$max_lines" ] || [ "$tok" -gt "$max_tok" ]; then
    status="WARN"
    WARN=$((WARN + 1))
  fi
  printf "  [%-4s] %-32s %-12s %3d/%-3d lines  ~%4d/%-4d tok\n" "$status" "$dir" "($kind)" "$lines" "$max_lines" "$tok" "$max_tok"
done

echo "-- 2. Retired skill names in live docs --"
RETIRED_RE='neuron-looper-(diagram|crosscheck|debate|readme|lintcollect|testcase)'
retired_hits="$(grep -rnE "$RETIRED_RE" \
  "$SKILLS_ROOT"/neuron-looper-* "$SKILLS_ROOT"/*-looper-milestone "$SKILLS_ROOT"/*-testcase \
  2>/dev/null \
  | grep -vE 'CHANGELOG\.md:|history-notes\.md:|skeleton-history\.md:|case-law\.md:|versions\.md:|checklist-legacy\.md:|lint-family\.sh:|\.bak' \
  | grep -vE '/neuron-looper-initialize/references/modes\.md:[0-9]+:.*→' \
  || true)"
if [ -n "$retired_hits" ]; then
  echo "  [FAIL] Live references to retired skill names:"
  printf '%s\n' "$retired_hits" | sed 's/^/    /'
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   Zero live references to retired skill names."
fi

echo "-- 3. Retired code-diff image renderer --"
diff_hits="$(grep -rnE 'diff-svg' \
  "$SKILLS_ROOT"/neuron-looper-* "$SKILLS_ROOT"/*-looper-milestone \
  2>/dev/null \
  | grep -vE 'CHANGELOG\.md:|history-notes\.md:|case-law\.md:|lint-family\.sh:|\.bak' \
  || true)"
if [ -n "$diff_hits" ]; then
  echo "  [FAIL] Code diffs are posted as text (git diff + --stat); remove the image renderer reference:"
  printf '%s\n' "$diff_hits" | sed 's/^/    /'
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   Zero references to the retired code-diff renderer."
fi

echo "-- 4. Backup files and orphaned retired directories --"
residue=""
for d in diagram crosscheck debate readme lintcollect testcase; do
  if [ -d "$SKILLS_ROOT/neuron-looper-$d" ]; then
    residue="${residue}orphan dir: $SKILLS_ROOT/neuron-looper-$d"$'\n'
  fi
done
baks="$(find "$SKILLS_ROOT"/neuron-looper-* "$SKILLS_ROOT"/*-looper-milestone -maxdepth 3 -name '*.bak*' 2>/dev/null || true)"
if [ -n "$baks" ]; then
  residue="${residue}${baks}"$'\n'
fi
if [ -n "$residue" ]; then
  echo "  [WARN] Residue found:"
  printf '%s' "$residue" | sed 's/^/    /'
  WARN=$((WARN + 1))
else
  echo "  [OK]   Zero backup or orphaned retired directories."
fi

echo "-- 5. Term tables (project genome) --"
GATE="$SKILLS_ROOT/neuron-looper-core/scripts/term-gate.sh"
if [ -f "$GATE" ]; then
  for inst_dir in "$SKILLS_ROOT"/*-looper-milestone; do
    [ -d "$inst_dir" ] || continue
    inst="$(basename "$inst_dir")"
    prefix="${inst%-looper-milestone}"
    if [ -f "$inst_dir/references/${prefix}.genome.md" ]; then
      tf="$inst_dir/references/${prefix}.genome.md"
    elif [ -f "$inst_dir/references/terms.md" ]; then
      tf="$inst_dir/references/terms.md"
    else
      echo "  [WARN] $inst: no <prefix>.genome.md or terms.md"
      WARN=$((WARN + 1))
      continue
    fi
    rc=0; out="$(timeout 60 "$BASH" "$GATE" "$tf" 2>&1)" || rc=$?
    last="$(printf '%s\n' "$out" | tail -1)"
    if [ $rc -ne 0 ]; then
      echo "  [FAIL] $inst: $last"
      printf '%s\n' "$out" | grep -E '^\s+\[FAIL' | head -5 | sed 's/^/    /'
      FAIL=$((FAIL + 1))
    elif [[ "$last" == term-gate:\ SKIP* ]]; then
      echo "  [SKIP] $inst: not upgraded to the genome form (modes.md step 10) [$tf]"
    else
      echo "  [OK]   $inst: $last  ($(basename "$tf"))"
    fi
  done
else
  echo "  [WARN] neuron-looper-core/scripts/term-gate.sh missing"
  WARN=$((WARN + 1))
fi

echo "-- 6. Cross-vendor review required at term stage --"
xv="$(grep -rniE 'cross-vendor review|异厂商评审' \
  "$SKILLS_ROOT"/neuron-looper-* 2>/dev/null \
  | grep -vE '/neuron-looper-milestone/|CHANGELOG\.md:|versions\.md:|lint-family\.sh:|\.bak|term-pointers\.md:.*(does not belong|No independent review)|modes\.md:.*(cross-vendor review of terms|v73 wording)|checklist\.md:.*cross-vendor review of terms|CHANGELOG' \
  || true)"
if [ -n "$xv" ]; then
  echo "  [FAIL] A live skill file still asks for a cross-vendor review of terms (independent review is code-stage only):"
  printf '%s\n' "$xv" | sed 's/^/    /'
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   No skill file asks for a term-stage cross-vendor review."
fi
inst_xv="$(grep -lE '异厂商评审' "$SKILLS_ROOT"/*-looper-milestone/references/terms.md "$SKILLS_ROOT"/*-looper-milestone/references/*.genome.md 2>/dev/null || true)"
if [ -n "$inst_xv" ]; then
  echo "  [WARN] Instance term tables not yet upgraded still carry the old review wording (modes.md step 10):"
  printf '%s\n' "$inst_xv" | sed 's/^/    /'
  WARN=$((WARN + 1))
fi

echo "-- 7. Bare term IDs in human-facing output templates --"
# Warn only. IDs belong in the genome table, in code `see Txx`, and in the Terms: trailer — not in templates the model copies into chat, status, questions, summaries or review reports.
HUMAN_TMPL=(
  "$SKILLS_ROOT/neuron-looper-harness/references/status-report.md"
  "$SKILLS_ROOT/neuron-looper-harness/references/discussion-protocol.md"
  "$SKILLS_ROOT/neuron-looper-brainstorm/references/veto-cost-output.md"
  "$SKILLS_ROOT/neuron-looper-engineering/references/review-brief.md"
  "$SKILLS_ROOT/neuron-looper-engineering/references/review-report.md"
  "$SKILLS_ROOT/neuron-looper-testify/references/developer-side.md"
  "$SKILLS_ROOT/neuron-looper-pm/SKILL.md"
)
# Skip prohibition / tooling lines so the rule itself can mention IDs.
EXCL='never use|never write|never a bare|不用编号|不要使用|不得使用|禁止使用|不要写|不得出现|面向人|plain name only|see Txx|Terms:|internal index|machine-checked|placeholder'
bare=""
for f in "${HUMAN_TMPL[@]}"; do
  [ -f "$f" ] || continue
  hits=$(grep -nE '\bT[0-9]{2,}\b' "$f" 2>/dev/null | grep -vE "$EXCL" || true)
  if [ -n "$hits" ]; then
    bare="${bare}${f#"$SKILLS_ROOT"/}:"$'\n'"$hits"$'\n'
  fi
done
if [ -n "$bare" ]; then
  echo "  [WARN] Human-facing templates still show a bare term ID (write the plain name; IDs stay in the genome table / see Txx / Terms: trailer):"
  printf '%s' "$bare" | sed 's/^/    /'
  WARN=$((WARN + 1))
else
  echo "  [OK]   Human-facing output templates do not show bare term IDs."
fi

echo "-- 8. Option-card recommendation on answer cards --"
# Fail if the canonical card template or the brainstorm rules drop the required recommendation / no-recommendation sentences.
DP="$SKILLS_ROOT/neuron-looper-harness/references/discussion-protocol.md"
BS="$SKILLS_ROOT/neuron-looper-brainstorm/SKILL.md"
GP="$SKILLS_ROOT/neuron-looper-brainstorm/references/grill-protocol.md"
VO="$SKILLS_ROOT/neuron-looper-brainstorm/references/veto-cost-output.md"
missing=""
if [ ! -f "$DP" ]; then
  missing="${missing}discussion-protocol.md missing"$'\n'
else
  grep -qF '（推荐）' "$DP" || missing="${missing}discussion-protocol.md: missing （推荐）"$'\n'
  grep -qF '本次不做推荐，因为' "$DP" || missing="${missing}discussion-protocol.md: missing 本次不做推荐，因为"$'\n'
fi
for f in "$BS" "$GP" "$VO"; do
  [ -f "$f" ] || { missing="${missing}${f#"$SKILLS_ROOT"/} missing"$'\n'; continue; }
  grep -qF '本次不做推荐，因为' "$f" || missing="${missing}${f#"$SKILLS_ROOT"/}: missing 本次不做推荐，因为"$'\n'
done
if [ -n "$missing" ]; then
  echo "  [FAIL] Option-card / 答题卡 rules must mark a recommendation (first, tagged) or say none is recommendable and why:"
  printf '%s' "$missing" | sed 's/^/    /'
  FAIL=$((FAIL + 1))
else
  echo "  [OK]   Option-card templates require （推荐） or 本次不做推荐，因为."
fi

echo "=== Summary: FAIL=$FAIL WARN=$WARN ==="
[ "$FAIL" -eq 0 ]
