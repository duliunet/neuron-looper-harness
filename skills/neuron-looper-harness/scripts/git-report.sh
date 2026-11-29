#!/usr/bin/env bash
# Workspace-wide git commit status, read-only.
# Reports every git repository within 3 nested levels of the scan root
# (root itself + root/a + root/a/b + root/a/b/c).
#
# Usage: git-report.sh [scan-root]
#   default scan root = parent of the current repository's top level
#   (the usual workspace layout: workspace/<repo>), fallback = $PWD
#
# Output: comment lines (# root / # depth / # summary) plus one TSV row per repo:
#   repo<TAB>branch<TAB>head<TAB>dirty<TAB>unpushed<TAB>upstream
# dirty    = non-ignored changed paths (staged + unstaged + untracked)
# unpushed = commits ahead of upstream; "-" when the repo has no upstream
set -u

if [ "${1:-}" != "" ]; then
	root=$1
elif top=$(git rev-parse --show-toplevel 2>/dev/null); then
	root=$(dirname "$top")
else
	root=$PWD
fi

if [ ! -d "$root" ]; then
	echo "scan root not found: $root" >&2
	exit 2
fi
root=$(cd "$root" && pwd -P)

# Discovery and per-repo facts come from gitfacts.py (read-only; same depth-3 rule and pruned dirs).
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
facts() { python3 "$here/gitfacts.py" "$@"; }
# A failed discovery (no python3, a crash) must not look like "no repositories".
found=$(SPEC_AUDIT_REPOS= facts repos "$root") || { echo "SKIP git-report: gitfacts.py failed (python3 missing or crashed)"; exit 0; }
repos=()
while IFS= read -r rel; do
	case $rel in SKIP* | '') continue ;; esac
	if [ "$rel" = . ]; then repos+=("$root"); else repos+=("$root/$rel"); fi
done <<<"$found"

printf '# root\t%s\n' "$root"
printf '# depth\t3\n'
printf '# repo\tbranch\thead\tdirty\tunpushed\tupstream\n'

total=0
dirty_repos=0
unpushed_repos=0
no_upstream=0

for repo in "${repos[@]}"; do
	[ -d "$repo" ] || continue
	rel=${repo#"$root"}
	rel=${rel#/}
	[ -z "$rel" ] && rel=.

	row=$(facts state "$repo")
	case $row in
	SKIP*) branch='?' head='-' dirty='?' unpushed='?' upstream='?' ;;
	*) IFS=$'\t' read -r branch head dirty unpushed upstream <<<"$row" ;;
	esac
	[ "$upstream" = "-" ] && no_upstream=$((no_upstream + 1))

	printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$rel" "$branch" "$head" "$dirty" "$unpushed" "$upstream"
	total=$((total + 1))
	[ "$dirty" != "0" ] && [ "$dirty" != "?" ] && dirty_repos=$((dirty_repos + 1))
	[ "$unpushed" != "0" ] && [ "$unpushed" != "-" ] && [ "$unpushed" != "?" ] && unpushed_repos=$((unpushed_repos + 1))
done

printf '# summary\trepos=%d\tdirty_repos=%d\tunpushed_repos=%d\tno_upstream=%d\n' \
	"$total" "$dirty_repos" "$unpushed_repos" "$no_upstream"
