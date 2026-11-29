#!/usr/bin/env bash
# machine-probe.sh — read-only check of *machine-level* prerequisites for a looper workspace.
#
# Why: a <prefix>-looper-milestone records the domain (repos, remote, owners, toolchain)
# in references/repo-map.md, but a new machine also needs things repo-map never records:
# credentials file, the agent-side plugin, script interpreters, the worktree base dir.
# Missing any of them looks like "the skill is broken" two hours later. Probe first.
#
# Usage: machine-probe.sh [options]
#   -w <dir>       workspace root (default: walk up from cwd until .vscode exists)
#   --prefix <p>   project prefix under .vscode/docs/<p>/ (default: from .active-spec)
#   --repos "a b"  repo paths relative to the workspace root (default: auto from spec paths)
#   --remote       also probe git remote reachability (network, ~10s per repo)
#   --api          also probe the GitLab API + token (network, ~5s)
#   -h             help
#
# Exit: 0 every check passed · 1 warnings only · 2 at least one hard failure.
# Never installs, never writes, never prints secret values.

set -u

usage() {
	sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
	exit 2
}

ws=""
prefix=""
repos=""
probe_remote=0
probe_api=0
while [ $# -gt 0 ]; do
	case "$1" in
	-w) ws=${2:-}; shift 2 ;;
	--prefix) prefix=${2:-}; shift 2 ;;
	--repos) repos=${2:-}; shift 2 ;;
	--remote) probe_remote=1; shift ;;
	--api) probe_api=1; shift ;;
	-h | --help) usage ;;
	*) echo "unknown option: $1" >&2; usage ;;
	esac
done

if [ -z "$ws" ]; then
	dir=$PWD
	while [ "$dir" != "/" ]; do
		if [ -d "$dir/.vscode" ]; then ws=$dir; break; fi
		dir=$(dirname "$dir")
	done
fi
[ -n "$ws" ] && [ -d "$ws/.vscode" ] || { echo "FAIL: no .vscode found; pass -w <workspace>" >&2; exit 2; }
ws=$(cd "$ws" && pwd)

fail=0
warn=0
rows=""
row() { # level | check | detail
	rows="$rows$1|$2|${3//$'\n'/ }
"
	[ "$1" = FAIL ] && fail=$((fail + 1))
	[ "$1" = WARN ] && warn=$((warn + 1))
	return 0
}

# ---- 1. interpreters and CLI the family's scripts call ----
for tool in bash git node python3 curl; do
	if command -v "$tool" >/dev/null 2>&1; then
		row OK "tool:$tool" "$("$tool" --version 2>&1 | head -1 | cut -c1-40)"
	else
		row FAIL "tool:$tool" "not on PATH"
	fi
done

# ---- 2. workspace skeleton ----
for p in .vscode/docs .vscode/skills; do
	if [ -d "$ws/$p" ]; then row OK "path:$p" "$ws/$p"; else row FAIL "path:$p" "missing"; fi
done

# ---- 3. active spec pointer ----
ambiguous=0
if [ -z "$prefix" ] && [ -f "$ws/.vscode/docs/.active-prefix" ]; then
	prefix=$(awk 'NF {sub(/^[[:space:]]*/, ""); sub(/[[:space:]]*$/, ""); print; exit}' "$ws/.vscode/docs/.active-prefix")
	prefix=${prefix#[\"\'\`]}
	prefix=${prefix%[\"\'\`]}
fi
if [ -z "$prefix" ]; then
	pointers=()
	for pointer in "$ws"/.vscode/docs/*/.active-spec; do
		[ -f "$pointer" ] && pointers+=("$pointer")
	done
	if [ "${#pointers[@]}" -eq 1 ]; then
		prefix=$(basename "$(dirname "${pointers[0]}")")
	elif [ "${#pointers[@]}" -gt 1 ]; then
		candidates=$(for p in "${pointers[@]}"; do basename "$(dirname "$p")"; done | sort | tr '\n' '/' | sed 's:/$::')
		row WARN "prefix" "multiple active pointers ($candidates); pass --prefix or set .vscode/docs/.active-prefix"
		ambiguous=1
	fi
fi
if [ -n "$prefix" ]; then
	row OK "prefix" "$prefix"
	pointer="$ws/.vscode/docs/$prefix/.active-spec"
	if [ -f "$pointer" ]; then
		spec=$(awk 'NF {sub(/^[[:space:]]*/, ""); sub(/[[:space:]]*$/, ""); print; exit}' "$pointer")
		spec=${spec#[\"\'\`]}
		spec=${spec%[\"\'\`]}
		case "$spec" in
		/*) specpath=$spec ;;
		*) specpath="$ws/$spec"; [ -f "$specpath" ] || specpath="$(dirname "$pointer")/$spec" ;;
		esac
		if [ -n "$spec" ] && [ -f "$specpath" ]; then row OK "active-spec" "$spec"; else row FAIL "active-spec" "pointer names a missing file: $spec"; fi
	else
		row WARN "active-spec" "no pointer under .vscode/docs/$prefix/"
	fi
else
	[ "$ambiguous" -eq 1 ] || row WARN "prefix" "no project with .active-spec; pass --prefix"
fi

# ---- 4. credentials file (presence only; values never printed) ----
envfile="$ws/.vscode/.env"
if [ -f "$envfile" ]; then
	row OK "env" "$envfile"
	for key in GITLAB_TOKEN GL_API; do
		if grep -qE "^[[:space:]]*(export[[:space:]]+)?$key=" "$envfile"; then
			row OK "env:$key" "set"
		else
			row WARN "env:$key" "absent in .vscode/.env (only needed for forge work)"
		fi
	done
else
	row WARN "env" "no .vscode/.env (needed for forge/API work)"
fi

# ---- 5. repos exist and are git working trees ----
if [ -z "$repos" ] && [ -n "${specpath:-}" ] && [ -f "$specpath" ]; then
	for cand in $(grep -oE '`[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)+`' "$specpath" 2>/dev/null |
		tr -d '`' | cut -d/ -f1-2 | sort -u); do
		[ -d "$ws/$cand/.git" ] && repos="$repos $cand"
	done
	repos=$(printf '%s\n' $repos | sort -u | tr '\n' ' ')
fi
gitfacts=""
for cand in "$ws/.vscode/skills/neuron-looper-harness/scripts/gitfacts.py" \
	"$(dirname "${BASH_SOURCE[0]}")/../../neuron-looper-harness/scripts/gitfacts.py"; do
	[ -f "$cand" ] && command -v python3 >/dev/null 2>&1 && { gitfacts=$cand; break; }
done
if [ -n "${repos// /}" ]; then
	row OK "repos" "$repos"
	for r in $repos; do
		if [ -d "$ws/$r/.git" ] && [ -n "$gitfacts" ]; then
			# harness gitfacts.py (read-only): branch head dirty unpushed upstream [remote]
			flag=""; [ "$probe_remote" = 1 ] && flag=--remote
			IFS=$'\t' read -r branch _ dirty _ _ remote <<<"$(python3 "$gitfacts" state "$ws/$r" --uall $flag 2>/dev/null)"
			case $branch in SKIP*|"") branch="?" dirty="?" ;; esac
			[ "$branch" = "(detached)" ] && branch=HEAD
			row OK "repo:$r" "branch=$branch dirty=$dirty"
			if [ "$probe_remote" = 1 ]; then
				if [ "${remote:-}" = reachable ]; then
					row OK "remote:$r" "reachable"
				else
					row FAIL "remote:$r" "git ls-remote failed (ssh key / host / proxy)"
				fi
			fi
		elif [ -d "$ws/$r/.git" ]; then
			# fallback when the harness script is not reachable: inline git reads
			branch=$(git -C "$ws/$r" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "?")
			dirty=$(git -C "$ws/$r" status --porcelain -uall 2>/dev/null | wc -l)
			row OK "repo:$r" "branch=$branch dirty=$dirty"
			if [ "$probe_remote" = 1 ]; then
				if timeout 10 git -C "$ws/$r" ls-remote --heads origin >/dev/null 2>&1; then
					row OK "remote:$r" "reachable"
				else
					row FAIL "remote:$r" "git ls-remote failed (ssh key / host / proxy)"
				fi
			fi
		else
			row FAIL "repo:$r" "missing or not a git working tree"
		fi
	done
else
	row WARN "repos" "none given and none inferable from the spec; pass --repos"
fi

# ---- 6. agent-side plugin (entry anchor + checkpoint) ----
plugin_root="${OPENCODE_CONFIG:-$HOME/.config/opencode}/plugins"
plugin_home="$plugin_root/looper-goal-cron"
[ -d "$plugin_home" ] || plugin_home="$plugin_root/neuron-looper"
if [ -d "$plugin_home" ]; then
	for f in index.js entry-pack.js; do
		if [ -f "$plugin_home/$f" ]; then row OK "plugin:$f" "$plugin_home"; else row FAIL "plugin:$f" "missing (entry anchor + checkpoint do nothing)"; fi
	done
	if [ -f "$plugin_home/checkpoint.js" ]; then
		row OK "plugin:checkpoint.js" "present"
	else
		row WARN "plugin:checkpoint.js" "absent: no 30-call self-check (older plugin)"
	fi
	if [ -f "$plugin_home/entry-pack.js" ] && ! grep -q 'stageMarker' "$plugin_home/entry-pack.js"; then
		row WARN "plugin:version" "entry-pack predates v57 (no stage hint / inspect); reinstall"
	fi
	if [ -f "$plugin_home/checkpoint.js" ] && ! grep -q 'compactionRecoveryText' "$plugin_home/checkpoint.js"; then
		row WARN "plugin:version" "checkpoint predates compaction recovery; reinstall"
	fi
else
	row WARN "plugin" "no $plugin_home (entry anchor / checkpoint unavailable)"
fi

# ---- 7. temp and worktree base ----
fs=$(findmnt -no FSTYPE -T /tmp 2>/dev/null | awk 'END{print (NR ? $0 : "?")}')
if [ "$fs" = tmpfs ]; then
	row WARN "/tmp" "tmpfs (RAM): keep worktrees and TMPDIR under \$HOME/tmp"
else
	row OK "/tmp" "fstype=$fs"
fi
if [ -d "$HOME/tmp" ]; then row OK "worktree-base" "$HOME/tmp"; else row WARN "worktree-base" "no \$HOME/tmp (per-slice worktrees land here)"; fi

# ---- 8. optional: GitLab API + token ----
if [ "$probe_api" = 1 ]; then
	api="${GL_API:-}"
	if [ -z "$api" ] && [ -f "$envfile" ]; then
		api=$(grep -E '^[[:space:]]*(export[[:space:]]+)?GL_API=' "$envfile" | tail -1 | cut -d= -f2- | tr -d '"'"'"' ')
	fi
	tok="${GITLAB_TOKEN:-}"
	if [ -z "$tok" ] && [ -f "$envfile" ]; then
		tok=$(grep -E '^[[:space:]]*(export[[:space:]]+)?GITLAB_TOKEN=' "$envfile" | tail -1 | cut -d= -f2- | tr -d '"'"'"' ')
	fi
	if [ -z "$api" ] || [ -z "$tok" ]; then
		row FAIL "api" "GL_API or GITLAB_TOKEN not set (env or .vscode/.env)"
	elif [ "$(timeout 8 curl -sk -o /dev/null -w '%{http_code}' --noproxy '*' -H "PRIVATE-TOKEN: $tok" "$api/version" 2>/dev/null)" = 200 ]; then
		row OK "api" "$api"
	else
		row FAIL "api" "no 200 from $api/version (wrong port / token / proxy)"
	fi
fi

# ---- report ----
printf '%-5s %-22s %s\n' LEVEL CHECK DETAIL
printf '%s' "$rows" | while IFS='|' read -r level check detail; do
	[ -n "$level" ] && printf '%-5s %-22s %s\n' "$level" "$check" "$detail"
done
echo
echo "summary: fail=$fail warn=$warn (workspace: $ws)"
[ "$fail" -gt 0 ] && exit 2
[ "$warn" -gt 0 ] && exit 1
exit 0
