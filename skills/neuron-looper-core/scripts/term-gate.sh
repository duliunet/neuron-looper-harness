#!/usr/bin/env bash
# term-gate.sh — read-only checker for a project's term table (the project "genome").
# Reads files only (grep / awk / git show); writes nothing; no network; never prints file bodies beyond path:line hits.
# Rules: neuron-looper-core/references/term-pointers.md (§7 gate items). Items 1, 2, 4–8 stay manual; this script covers
# 3, 9–15 (and the entry-scan warning). Item 16 is retired: specs are agent-to-agent and may cite IDs.
#
# Usage: term-gate.sh <prefix.genome.md|terms.md> [--spec FILE]... [--spec-dir DIR] [--code-root DIR]... [--base REV] [--impact Txx]
# Callers resolve the path: prefer <inst>/references/<prefix>.genome.md, fall back to terms.md if the instance is not yet renamed.
#   --spec FILE          the working spec: checked for section basis lines (names or IDs), the plan table, IDs of missing / retired rows
#   --spec-dir DIR       every spec-*.md of the milestone: checked only for entry-scan state; used by --impact and dangling-row warnings
#   --code-root           code trees to check for `see Txx` pointers
#   --base REV            git revision to compare the table against for propagation (default HEAD)
#   --impact Txx          print the impact list of a term (descendants + every place citing them), then exit 0
# Exit: 0 PASS (warnings allowed) · 1 FAIL · 2 usage error. Old-format tables (no 类别 column) → SKIP, exit 0.
[ "${BASH_VERSINFO[0]:-0}" -ge 4 ] || { echo "term-gate.sh needs bash 4+ (macOS: see README Prerequisites)" >&2; exit 2; }
if [ -z "${TERM_GATE_INNER:-}" ]; then
  TERM_GATE_INNER=1 exec timeout 60 "$BASH" "$0" "$@"
fi
set -uo pipefail
export LC_ALL=C.UTF-8

TABLE=""; SPECS=(); DIRSPECS=(); SPECDIR=""; CODES=(); BASE="HEAD"; BASE_SET=0; IMPACT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --spec|--spec-dir|--code-root|--base|--impact) [ $# -ge 2 ] && [ -n "$2" ] || { echo "missing value for $1" >&2; exit 2; } ;;&
    --spec) SPECS+=("$2"); shift 2 ;;
    --spec-dir) SPECDIR="$2"; shift 2 ;;
    --code-root) CODES+=("$2"); shift 2 ;;
    --base) BASE="$2"; BASE_SET=1; shift 2 ;;
    --impact) IMPACT="$2"; shift 2 ;;
    -h|--help) sed -n 2,14p "$0"; exit 0 ;;
    -*) echo "unknown option: $1" >&2; exit 2 ;;
    *) TABLE="$1"; shift ;;
  esac
done
[ -n "$TABLE" ] && [ -f "$TABLE" ] || { echo "usage: term-gate.sh <prefix.genome.md|terms.md> [options]" >&2; exit 2; }
if [ -n "$SPECDIR" ] && [ -d "$SPECDIR" ]; then
  while IFS= read -r f; do DIRSPECS+=("$f"); done < <(find "$SPECDIR" -maxdepth 1 -type f -name 'spec-*.md' | sort)
fi
ALLSPECS=(); declare -A _seen=()
for f in "${SPECS[@]}" "${DIRSPECS[@]}"; do
  k=$(realpath -m -- "$f"); [ -n "${_seen[$k]:-}" ] && continue; _seen[$k]=1; ALLSPECS+=("$f")
done

# ---- table parser: header-driven (Chinese or English column names); prints 0x1f-separated rows
PARSE='
BEGIN{US="\037"; hdr=0}
{sub(/\r$/,"")}
function key(s){
  if(s=="术语"||s=="名称"||s=="Term"||s=="Name")return "name"
  if(s=="类别"||s=="Category")return "cat"
  if(s=="根/长"||s=="根长"||s=="Root/Grown")return "kind"
  if(s=="父词"||s=="Parents"||s=="Parent")return "par"
  if(s=="状态"||s=="Status")return "status"
  if(s=="来源"||s=="Source")return "src"
  if(s=="旧称"||s=="Former names"||s=="Aliases")return "alias"
  if(s=="核对测试"||s=="Check test")return "test"
  if(s=="判法"||s=="Decision method")return "method"
  if(s=="阈值"||s=="Thresholds")return "thr"
  if(s=="定义"||s=="Definition")return "def"
  return ""
}
/^\|/ {
  line=$0; gsub(/\\\|/,"\001",line)
  n=split(line,c,"|")
  for(i=1;i<=n;i++){gsub(/^[ \t]+|[ \t]+$/,"",c[i]); gsub(/\001/,"|",c[i])}
  if(c[2]=="ID"){delete m; for(i=2;i<n;i++){k=key(c[i]); if(k!="")m[k]=i}; hdr=1; print "H" US (("cat" in m)?1:0); next}
  if(hdr && c[2] ~ /^T[0-9]+$/){
    split("name cat kind par status src alias test method thr def",f," ")
    o=c[2]
    for(j=1;j<=11;j++){v=(f[j] in m)?c[m[f[j]]]:""; o=o US v}
    print o
  }
}'
parse() { awk "$PARSE"; }
section() { # section <file> <heading-regex> : lines under the heading until the next heading
  awk -v re="$2" '{sub(/\r$/,"")} /^#+ /{on=($0 ~ re)?1:0; next} on{print}' "$1"
}
cfg() { tr -d '\r' < "$1" | grep -E "^>? ?($2)[:：]" | head -1 | sed -E "s/^>? ?($2)[:：][[:space:]]*//; s/[[:space:]]+$//"; }
strip_fences() { # strip_fences <file> : same line count, CR removed, lines inside ``` / ~~~ fences blanked; exit 1 if a fence never closes
  awk '{ sub(/\r$/, "") }
    fence == "" {
      if (match($0, /^( |  |   )?(```+|~~~+)/)) {
        s = substr($0, RSTART, RLENGTH); gsub(/ /, "", s)
        if (substr(s, 1, 1) == "`" && index(substr($0, RSTART + RLENGTH), "`")) { print; next }  # inline code, not a fence
        fence = s; print ""; next
      }
      print; next
    }
    { t = $0; sub(/^( |  |   )?/, "", t); sub(/[ \t]+$/, "", t)
      if (substr(t, 1, 1) == substr(fence, 1, 1) && t ~ /^(`+|~+)$/ && length(t) >= length(fence)) fence = ""
      print "" }
    END { exit (fence != "") }' "$1"
}

declare -A NAME CAT KIND PAR STATUS SRC ALIAS TEST METHOD THR DEF
IDS=(); HASCAT=1
while IFS=$'\037' read -r id name cat kind par status src alias test method thr def; do
  if [ "$id" = "H" ]; then HASCAT="$name"; continue; fi
  IDS+=("$id"); NAME[$id]=$name; CAT[$id]=$cat; KIND[$id]=$kind; PAR[$id]=$par; STATUS[$id]=$status
  SRC[$id]=$src; ALIAS[$id]=$alias; TEST[$id]=$test; METHOD[$id]=$method; THR[$id]=$thr; DEF[$id]=$def
done < <(parse < "$TABLE")

if [ "$HASCAT" != "1" ]; then
  echo "term-gate: SKIP (${#IDS[@]} rows; 表头无「类别」列 = 旧格式, 未做基因组升级)"; exit 0
fi

MODE_RAW=$(cfg "$TABLE" "基因闸门|Genome gate"); MODE_RAW=${MODE_RAW:-hard}; MODE_ODD=""
case "$MODE_RAW" in
  宽限|grace|Grace|GRACE) MODE=宽限 ;;
  硬|hard|Hard|HARD) MODE=硬 ;;
  *) MODE=硬; MODE_ODD=$MODE_RAW ;;
esac
CAPROOT=$(cfg "$TABLE" "根词上限|Root cap"); CAPROOT=${CAPROOT:-12}; CAPROOT=${CAPROOT//[^0-9]/}; CAPROOT=${CAPROOT:-12}
CAPNAME=$(cfg "$TABLE" "名称上限|Name cap"); CAPNAME=${CAPNAME:-8}; CAPNAME=${CAPNAME//[^0-9]/}; CAPNAME=${CAPNAME:-8}

is_retired() { [[ "${STATUS[$1]:-}" == *retired* || "${STATUS[$1]:-}" == *作废* ]]; }
is_reconfirm() { [[ "${STATUS[$1]:-}" == *待复核* || "${STATUS[$1]:-}" == *reconfirm* || "${STATUS[$1]:-}" == *needs-review* ]]; }
parents_of() { grep -oE 'T[0-9]+' <<<"${PAR[$1]:-}" || true; }

descendants() { # descendants <id> : all transitive children (current table), one per line
  local seen=" " queue=("$1") cur i p
  while [ ${#queue[@]} -gt 0 ]; do
    cur=${queue[0]}; queue=("${queue[@]:1}")
    for i in "${IDS[@]}"; do
      for p in $(parents_of "$i"); do
        if [ "$p" = "$cur" ] && [[ "$seen" != *" $i "* ]]; then seen+="$i "; queue+=("$i"); echo "$i"; fi
      done
    done
  done
}

hits() { # hits <fixed-or-regex-flag> <pattern> <paths...> : path:line of matches, capped
  local flag="$1" pat="$2"; shift 2
  [ $# -gt 0 ] || return 0
  grep -rIn --exclude-dir=.git --exclude-dir=node_modules $flag -e "$pat" "$@" 2>/dev/null | cut -c1-130 | head -12 || true
}

# ---- --impact: the impact list of a term
if [ -n "$IMPACT" ]; then
  [ -n "${NAME[$IMPACT]:-}" ] || { echo "no such term: $IMPACT" >&2; exit 2; }
  echo "影响清单: $IMPACT「${NAME[$IMPACT]}」(${CAT[$IMPACT]}, ${KIND[$IMPACT]})"
  mapfile -t DESC < <(descendants "$IMPACT")
  if [ ${#DESC[@]} -eq 0 ]; then echo "子孙词: 无"; else
    echo "子孙词 (改了 $IMPACT 后须逐个复核, 状态先标「待复核」):"
    for d in "${DESC[@]}"; do echo "  $d「${NAME[$d]}」 父词: ${PAR[$d]}"; done
  fi
  echo "引用位置 (spec · 代码 · 测试 · 图, 逐项勾「已改」或「仍成立 + 理由」):"
  for t in "$IMPACT" "${DESC[@]}"; do
    [ -n "$t" ] || continue
    echo " -- $t「${NAME[$t]}」"
    [ ${#ALLSPECS[@]} -gt 0 ] && { hits -E "\\b$t\\b" "${ALLSPECS[@]}"; hits -F "${NAME[$t]}" "${ALLSPECS[@]}"; } | sort -u | sed 's/^/    /'
    [ ${#CODES[@]} -gt 0 ] && { hits -E "\\b$t\\b" "${CODES[@]}"; } | sed 's/^/    /'
  done
  exit 0
fi

# ---- findings
FAILS=(); WARNS=(); FAILITEMS=""
fail() { FAILS+=("[FAIL #$1] $2"); FAILITEMS+=" $1"; }
warn() { WARNS+=("[WARN #$1] $2"); }
gene() { # gene <item> <msg> : items 9–15 are warnings in the grace period
  if [ "$MODE" = "宽限" ]; then warn "$1" "(宽限) $2"; else fail "$1" "$2"; fi
}
[ -z "${MODE_ODD:-}" ] || warn cfg "基因闸门取值「$MODE_ODD」无法识别, 按硬模式处理"

# #3 confirmed row without a source (always hard)
for id in "${IDS[@]}"; do
  if [[ "${STATUS[$id]}" == confirmed* ]] && [ -z "${SRC[$id]}" ]; then fail 3 "$id「${NAME[$id]}」状态 confirmed 但来源为空"; fi
done

# #9 genealogy + #10 roots + #15 theory basis
ROOTS=0
for id in "${IDS[@]}"; do
  is_retired "$id" && continue
  case "${CAT[$id]}" in 需求|need|Need|架构|architecture|Architecture|算法|algorithm|Algorithm|理论|theory|Theory|逻辑|logic|Logic|约束|constraint|Constraint) ;; *) gene 9 "$id「${NAME[$id]}」类别「${CAT[$id]}」不在 需求/架构/算法/理论/逻辑/约束 (need/architecture/algorithm/theory/logic/constraint) 之内" ;; esac
  mapfile -t PS < <(parents_of "$id")
  case "${KIND[$id]}" in
    根|root|Root)
      ROOTS=$((ROOTS+1))
      [ ${#PS[@]} -eq 0 ] || gene 9 "$id 是根词却写了父词: ${PAR[$id]}"
      [[ "${STATUS[$id]}" == confirmed* ]] || gene 10 "根词 $id「${NAME[$id]}」未经用户确认 (状态: ${STATUS[$id]})" ;;
    长|grown|Grown)
      [ ${#PS[@]} -gt 0 ] || gene 9 "$id 是长出来的词, 但没有父词"
      for p in "${PS[@]}"; do
        if [ -z "${NAME[$p]:-}" ]; then gene 9 "$id 的父词 $p 不存在"
        elif is_retired "$p"; then gene 9 "$id 的父词 $p 已作废"; fi
      done ;;
    *) gene 9 "$id「根/长」列必须是 根/root 或 长/grown (现为「${KIND[$id]}」)" ;;
  esac
  # cycle: does any ancestor path return to $id ?
  for d in $(descendants "$id"); do [ "$d" = "$id" ] && { gene 9 "$id 的家谱成环"; break; }; done
  if [ "${CAT[$id]}" = "理论" ] || [ "${CAT[$id]}" = "theory" ] || [ "${CAT[$id]}" = "Theory" ]; then
    if [ -z "${SRC[$id]}" ] || ! grep -qE '论文|协议|标准|RFC|文档|实测|测量|源码|代码|\.md|\.go|http|doi' <<<"${SRC[$id]}"; then
      gene 15 "理论词 $id「${NAME[$id]}」要写外部依据 (论文 / 协议文档 / 实测 / 源码), 来源列现为「${SRC[$id]}」"
    fi
  fi
done
[ "$ROOTS" -le "$CAPROOT" ] || gene 10 "根词 $ROOTS 个, 超过上限 $CAPROOT"

# #12 plain names: length, ASCII, several names in one cell, deny list, duplicates, collisions with former names
PROPER=" "
while IFS= read -r l; do
  n=$(awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/,"",$2); print $2}' <<<"$l")
  case "$n" in ""|名称*|Name*|---*|:--*) ;; *) PROPER+="$n " ;; esac
done < <(section "$TABLE" '专有名词|Proper names|Proper nouns' | grep -E '^\|' || true)
DENY="$(dirname "$TABLE")/jargon-deny.txt"
for id in "${IDS[@]}"; do
  is_retired "$id" && continue
  n=${NAME[$id]}
  [ ${#n} -le "$CAPNAME" ] || gene 12 "$id「$n」名称 ${#n} 字, 超过上限 $CAPNAME"
  if [[ "$n" =~ [A-Za-z0-9_] ]] && [[ "$PROPER" != *" $n "* ]]; then gene 12 "$id「$n」含英文 / 数字 / 下划线, 不是大白话 (确属项目专有名词的, 登记进「专有名词」表)"; fi
  if [[ "$n" == *"/"* || "$n" == *"、"* || "$n" == *"／"* || "$n" == *" "* || "$n" == *","* || "$n" == *"，"* ]]; then gene 12 "$id「$n」一行写了不止一个名字 (一行一个概念、一个名字)"; fi
  if [ -f "$DENY" ]; then
    while IFS= read -r bad; do
      [ -n "$bad" ] && [[ "$n" == *"$bad"* ]] && gene 12 "$id「$n」含黑话词「$bad」(jargon-deny.txt)"
    done < "$DENY"
  fi
  for o in "${IDS[@]}"; do
    [ "$o" = "$id" ] && continue
    is_retired "$o" && continue
    [ "${NAME[$o]}" = "$n" ] && gene 12 "$id 与 $o 重名「$n」"
    while IFS= read -r a; do
      a=$(sed -E 's/^[ \t]+|[ \t]+$//g' <<<"$a")
      [ -n "$a" ] && [ "$a" = "$n" ] && gene 12 "$id「$n」与 $o 的旧称相同, 一个名字不能指两件事"
    done < <(tr '；;' '\n\n' <<<"${ALIAS[$o]}")
  done
done

# #13 propagation: a term whose definition / method / threshold changed vs the base revision → descendants must be 待复核
# Resolve symlinks first: a linked table or directory must compare the real file, not the link.
ABS=$(realpath -- "$TABLE")
TOP=$(git -C "$(dirname "$ABS")" rev-parse --show-toplevel 2>/dev/null || true)
[ -n "$TOP" ] || [ "$BASE_SET" = 0 ] || warn 13 "这张表不在 git 仓库里, --base $BASE 没有生效"
if [ -n "$TOP" ]; then
  REL=${ABS#"$(realpath -- "$TOP")"/}
  if ! git -C "$TOP" rev-parse -q --verify "$BASE^{commit}" >/dev/null 2>&1; then
    [ "$BASE_SET" = 1 ] && { echo "unknown --base revision: $BASE" >&2; exit 2; }
    warn 13 "仓库里还没有 $BASE 这个版本, 本次未做传播比对"
  elif ! git -C "$TOP" cat-file -e "$BASE:$REL" 2>/dev/null; then
    warn 13 "$BASE 里还没有这张表 ($REL), 本次未做传播比对"
  else
    declare -A ODEF=() OMETH=() OTHR=()
    while IFS=$'\037' read -r id name cat kind par status src alias test method thr def; do
      [ "$id" = "H" ] && continue
      ODEF[$id]=$def; OMETH[$id]=$method; OTHR[$id]=$thr
    done < <(git -C "$TOP" show "$BASE:$REL" 2>/dev/null | parse)
    for id in "${IDS[@]}"; do
      [ -n "${ODEF[$id]+x}" ] || continue
      if [ "${ODEF[$id]}" != "${DEF[$id]}" ] || [ "${OMETH[$id]}" != "${METHOD[$id]}" ] || [ "${OTHR[$id]}" != "${THR[$id]}" ]; then
        for d in $(descendants "$id"); do
          is_retired "$d" && continue
          is_reconfirm "$d" || { [ "${ODEF[$d]:-}" != "${DEF[$d]}" ] && [ -n "${ODEF[$d]+x}" ]; } || \
            gene 13 "$id 的定义 / 判法 / 阈值相对 $BASE 改了, 子孙词 $d「${NAME[$d]}」还没标「待复核」/reconfirm"
        done
      fi
    done
  fi
fi
for id in "${IDS[@]}"; do
  is_reconfirm "$id" && warn 13 "$id「${NAME[$id]}」待复核 / reconfirm (进入施工前须清零)"
done


has_term_ref() { # 0 if text cites a live term by plain name or by the Txx id of a live row
  local t="$1" id
  for id in "${IDS[@]}"; do
    is_retired "$id" && continue
    [ -n "${NAME[$id]:-}" ] && grep -qF -- "${NAME[$id]}" <<<"$t" && return 0
  done
  for id in $(grep -oE '\bT[0-9]{2,}\b' <<<"$t"); do
    [ -n "${NAME[$id]:-}" ] && ! is_retired "$id" && return 0
  done
  return 1
}

# #11 orphans in specs + spec-cited IDs (#14 retired) + entry-scan state
EXEMPT='状态头|待你决定|术语与口径|目标与进度|用户既有决定|开发计划|Terms|决定清单|追记|记录|State head|Awaiting you|Goals and progress|Standing decisions|Development plan|Decision list'
SCANNED="$(section "$TABLE" '已扫描|Scanned' | grep -E '^- ' || true)"
for s in "${ALLSPECS[@]}"; do
  [ -f "$s" ] || continue
  bn=$(basename "$s")
  grep -qF -- "$bn" <<<"$SCANNED" || warn 11 "入口扫描还没处理这份 spec: $bn (见 spec-control Stage 0d)"
done
for s in "${SPECS[@]}"; do
  [ -f "$s" ] || continue
  bn=$(basename "$s")
  content=$(strip_fences "$s") || gene 11 "$bn 有没闭合的代码围栏 (\`\`\` 或 ~~~), 之后的内容都没检查"
  orphan=0
  while IFS= read -r h; do
    [[ "$h" =~ $EXEMPT ]] && continue
    body=$(awk -v hh="$h" '$0==hh{on=1;next} /^## /{if(on)exit} on{print}' <<<"$content")
    bline=$(grep -E '^(\*\*)?(依据|Basis)(\*\*)?[:：]' <<<"$body" | head -1 || true)
    if [ -z "$bline" ] || ! has_term_ref "$bline"; then
      orphan=$((orphan+1)); [ $orphan -le 3 ] && gene 11 "$bn 章节「${h#\#\# }」没有「依据：」加术语名或编号的行"
    fi
  done < <(grep -E '^## ' <<<"$content")
  [ $orphan -gt 3 ] && gene 11 "$bn 另有 $((orphan-3)) 个章节没有「依据：」加术语名或编号的行 (共 $orphan 个)"
  # plan table
  hl=$(grep -nE '^\|.*(功能模块|Feature module)' <<<"$content" | head -1 | cut -d: -f1 || true)
  if [ -n "$hl" ]; then
    hdrline=$(sed -n "${hl}p" <<<"$content")
    if ! grep -qE '依据术语|依据|Basis terms|Terms cited|Basis' <<<"$hdrline"; then gene 11 "$bn 开发计划表没有「依据术语」/Basis terms 列"
    else
      miss=0
      while IFS= read -r prow; do
        cell=$(awk -F'|' -v h="$hdrline" 'BEGIN{n=split(h,hs,"|");ix=0;for(i=1;i<=n;i++)if(hs[i] ~ /依据|Basis|Terms cited/)ix=i} {print $ix}' <<<"$prow")
        has_term_ref "$cell" || miss=$((miss+1))
      done < <(awk -v start="$hl" 'NR>start+1 && /^\|/ {print; next} NR>start+1 {exit}' <<<"$content")
      [ "$miss" -eq 0 ] || gene 11 "$bn 开发计划表有 $miss 行没写依据术语 (请写术语名或编号)"
    fi
  fi
  # IDs in the spec must point at live rows (IDs themselves are fine: the spec is agent-to-agent)
  while IFS= read -r hit; do
    [ -z "$hit" ] && continue
    lineno=${hit%%:*}; rest=${hit#*:}
    [[ "$rest" =~ ^\|\ *T[0-9]+\ *\| ]] && continue
    for id in $(grep -oE '\bT[0-9]{2,}\b' <<<"$rest" | sort -u); do
      if [ -z "${NAME[$id]:-}" ]; then warn 14 "$bn:$lineno 引用了表里没有的 $id"
      elif is_retired "$id"; then gene 14 "$bn:$lineno 引用了已作废的 $id「${NAME[$id]}」"
      fi
    done
  done < <(grep -nE '\bT[0-9]{2,}\b' <<<"$content" || true)
done

# #14 code pointers: every `see Txx` names a live row
for root in "${CODES[@]}"; do
  [ -d "$root" ] || continue
  while IFS= read -r line; do
    for id in $(grep -oE 'see T[0-9]{2,}' <<<"$line" | sed 's/see //'); do
      if [ -z "${NAME[$id]:-}" ]; then gene 14 "代码里 see $id 指向表里没有的行: ${line%%:*}"
      elif is_retired "$id"; then gene 14 "代码里 see $id 指向已作废的行「${NAME[$id]}」: ${line%%:*}"; fi
    done
  done < <(grep -rIn --exclude-dir=.git --exclude-dir=node_modules -E 'see T[0-9]{2,}' "$root" 2>/dev/null | cut -c1-200 | head -3000 || true)
done

# warnings: open candidates; rows nobody cites
OPEN=$(section "$TABLE" '候选|Candidates' | grep -E '^\|' | awk -F'|' '$5 ~ /待问|pending/{c++} END{print c+0}')
[ "$OPEN" -eq 0 ] || warn 10 "候选表里有 $OPEN 条「待问」/pending, 入口时要逐条问用户"
if [ ${#ALLSPECS[@]} -gt 0 ]; then
  for id in "${IDS[@]}"; do
    is_retired "$id" && continue
    grep -qE "\\b$id\\b" "${ALLSPECS[@]}" 2>/dev/null || grep -qF -- "${NAME[$id]}" "${ALLSPECS[@]}" 2>/dev/null || warn 11 "$id「${NAME[$id]}」没有任何 spec 引用 (悬空)"
  done
fi

# ---- report
echo "term-gate 检查: $TABLE (模式: $MODE · 根词上限 $CAPROOT · 名称上限 $CAPNAME · ${#IDS[@]} 行 · 根词 $ROOTS)"
for w in "${WARNS[@]}"; do echo "  $w"; done
for f in "${FAILS[@]}"; do echo "  $f"; done
if [ ${#FAILS[@]} -gt 0 ]; then
  items=$(printf '%s\n' $FAILITEMS | sort -nu | paste -sd, -)
  echo "term-gate: FAIL #$items — ${FAILS[0]#*] }"
  exit 1
fi
echo "term-gate: PASS (${#IDS[@]} rows, ${#WARNS[@]} warns)"
