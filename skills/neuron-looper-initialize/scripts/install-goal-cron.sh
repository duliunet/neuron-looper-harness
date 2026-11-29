#!/usr/bin/env bash
# install-goal-cron.sh — install the goal / cron plugin bundle for OpenCode (skeleton v61).
#
# Scope: OpenCode only. Other agents are out of scope by user ruling; do not add
# Codex / Gemini branches here. Install is harness-gated: probe the hook surface
# read-only first, and only a green probe plus the user's explicit consent may
# build or install this bundle in the same round as the bundle's own `node --test`.
# On another harness record goal/cron=skipped or not applicable and do not run
# this script.
#
# The bundle is the full workspace plugin: goal_* tools, Cron* tools, the continuation
# loop AND the per-turn context hook (index.js imports its own entry-pack / checkpoint
# modules). It therefore must be the only per-turn context-hook plugin —
# two context hooks inject twice per request.
#
# The bundle also reads the advisory per-spec session lock (spec-lock.js). The lock
# file itself is written and released by the harness-independent CLI
# neuron-looper-harness/scripts/spec-lock.sh; this plugin only honours it.
#
# The skill does not vendor its own copy of the bundle (one implementation, no drift): the
# canonical copy rides with the harness skill at <skills>/neuron-looper-harness/assets/goal-cron/
# and is installed from there. A workspace copy at <workspace>/.vscode/plugins/<plugin>/ or an
# explicit --from remain valid sources.
#
# Usage: install-goal-cron.sh [options]
#   --yes | --dry-run    apply / plan only (default: plan only)
#   --verify-only        verify the installed bundle, never copy
#   --force              overwrite an existing install (no backup: the skill source is the
#                        single source of truth; reinstall from it to roll back)
#   --from <dir>         source directory (default: $LOOPER_PLUGIN_SRC, else the harness skill's
#                        assets/goal-cron/, else <workspace>/.vscode/plugins/neuron-looper)
#   --dir <path>         plugin root (default: ${XDG_CONFIG_HOME:-$HOME/.config}/opencode/plugins)
#   --name <dir>         install directory name (default: looper-goal-cron)
#   -h | --help          this text
#
# Exit: 0 installed+verified or verify ok · 1 unsupported agent / no source · 2 usage
#       3 already installed · 4 plan only (no --yes) · 5 a context hook is already provided
#       6 verification failed

set -u

apply=0
verify_only=0
force=0
source_dir=""
plugin_root=""
name=looper-goal-cron

usage() {
	awk 'NR > 1 { if ($0 == "set -u") exit; sub(/^# ?/, ""); print }' "$0"
	exit 2
}

while [ $# -gt 0 ]; do
	case "$1" in
	--yes) apply=1; shift ;;
	--dry-run) apply=0; shift ;;
	--verify-only) verify_only=1; shift ;;
	--force) force=1; shift ;;
	--from) source_dir=${2:-}; shift 2 ;;
	--dir) plugin_root=${2:-}; shift 2 ;;
	--name) name=${2:-}; shift 2 ;;
	-h | --help) usage ;;
	*) echo "unknown option: $1" >&2; usage ;;
	esac
done

say() { printf '%s\n' "$*"; }

SELF_DIR=$(cd "$(dirname "$0")" && pwd)

# OpenCode only (user ruling).
if [ -z "${OPENCODE:-}" ] && [ ! -d "$HOME/.config/opencode" ]; then
	say "SKIP: this installer is OpenCode-only; no OpenCode installation detected."
	exit 1
fi
[ -n "$plugin_root" ] || plugin_root=${XDG_CONFIG_HOME:-$HOME/.config}/opencode/plugins
target="$plugin_root/$name"

find_source() {
	[ -n "$source_dir" ] && return 0
	[ -n "${LOOPER_PLUGIN_SRC:-}" ] && { source_dir=$LOOPER_PLUGIN_SRC; return 0; }
	local canonical="$SELF_DIR/../../neuron-looper-harness/assets/goal-cron"
	if [ -d "$canonical" ]; then
		source_dir=$(cd "$canonical" && pwd)
		return 0
	fi
	local dir=$PWD
	while [ "$dir" != "/" ]; do
		if [ -d "$dir/.vscode/plugins/neuron-looper" ]; then
			source_dir="$dir/.vscode/plugins/neuron-looper"
			return 0
		fi
		dir=$(dirname "$dir")
	done
	return 1
}

verify_bundle() {
	local dir=$1 log
	[ -f "$dir/index.js" ] || { say "FAIL: $dir/index.js missing"; return 1; }
	[ -f "$dir/core.js" ] || { say "FAIL: $dir/core.js missing"; return 1; }
	[ -f "$dir/spec-lock.js" ] || { say "FAIL: $dir/spec-lock.js missing (spec-lock reader)"; return 1; }
	grep -q 'goal_start' "$dir/index.js" || { say "FAIL: no goal_start tool in $dir/index.js"; return 1; }
	grep -q 'CronCreate' "$dir/index.js" || { say "FAIL: no CronCreate tool in $dir/index.js"; return 1; }
	node --check "$dir/index.js" || return 1
	node --check "$dir/core.js" || return 1
	log=$(mktemp "${TMPDIR:-/tmp}/install-goal-cron.XXXXXX") || return 1
	if (cd "$dir" && node --test >"$log" 2>&1); then
		rm -f "$log"
		say "OK: goal + cron tools present, both files parse, bundle tests pass"
		return 0
	fi
	say "FAIL: bundle tests failed; output below"
	sed -n '1,40p' "$log"
	rm -f "$log"
	return 1
}

source_found=0
find_source && source_found=1

if [ "$verify_only" -eq 1 ]; then
	[ -d "$target" ] || { say "FAIL: $target is not installed"; exit 3; }
	verify_bundle "$target" || exit 6
	if [ "$source_found" -eq 1 ]; then
		drift=0
		for file in "$source_dir"/*.js "$source_dir/package.json"; do
			[ -f "$file" ] || continue
			base=$(basename "$file")
			cmp -s "$file" "$target/$base" || { say "DRIFT: $base differs from canonical"; drift=1; }
		done
		if [ "$drift" -eq 1 ]; then
			say "FAIL: installed bundle does not match canonical; reinstall with --force --yes"
			exit 6
		fi
		say "OK: installed bundle matches canonical ($source_dir)"
	else
		say "WARN: canonical source not found; drift not checked"
	fi
	say "Restart the client if it has not been restarted since the install."
	exit 0
fi

[ "$source_found" -eq 1 ] || {
	say "FAIL: no source bundle. Pass --from <dir>, or keep the plugin at"
	say "      <workspace>/.vscode/plugins/neuron-looper/ so a clone carries it."
	exit 1
}
[ -d "$source_dir" ] || { say "FAIL: source directory not found: $source_dir"; exit 1; }

# Any other context-hook provider means double injection: this bundle ships its own.
duplicates=""
for dir in "$plugin_root"/*/; do
	[ -d "$dir" ] || continue
	case "$(basename "$dir")" in *.bak.*) continue ;; esac
	case "$dir" in "$target"/*) continue ;; esac
	if grep -rqs 'session\.hook("context"' "$dir" 2>/dev/null || grep -rqs "session\.hook('context'" "$dir" 2>/dev/null; then
		duplicates="$duplicates $dir"
	fi
done

say "agent      : opencode (only supported target)"
say "source     : $source_dir"
say "target     : $target"
say "mode       : $([ "$apply" -eq 1 ] && echo install || echo 'plan only (add --yes to apply)')"
[ -n "$duplicates" ] && say "conflict   :$duplicates"

if [ -n "$duplicates" ]; then
	say ""
	say "REFUSED: another plugin already provides a per-turn context hook."
	say "This bundle includes its own hook, so installing both injects two packs per request."
	say "Remove the other per-turn context-hook plugin first (delete its directory, restart), then retry."
	exit 5
fi

if [ -d "$target" ] && [ "$force" -eq 0 ]; then
	say ""
	say "REFUSED: $target already exists. Use --verify-only to check it, or --force to replace."
	exit 3
fi

verify_bundle "$source_dir" || exit 6

if [ "$apply" -eq 0 ]; then
	say ""
	say "Plan: copy *.js + package.json into $target, self-test again, then record."
	say "Nothing was written. Re-run with --yes once the user consents (it edits the global"
	say "plugin directory)."
	exit 4
fi

# No backups: stage beside (never inside) the plugin root on the same filesystem, verify the
# staged copy, then swap it in. Nothing but the live plugin is ever left in the plugin root.
mkdir -p "$plugin_root" || { say "FAIL: cannot create $plugin_root"; exit 6; }
stage_parent=$(dirname "$plugin_root")
stage=$(mktemp -d "$stage_parent/.looper-goal-cron.stage.XXXXXX") || { say "FAIL: cannot create a staging dir in $stage_parent"; exit 6; }
old="$stage.old"
trap 'rm -rf "$stage" "$old"' EXIT
for file in "$source_dir"/*.js "$source_dir/package.json"; do
	[ -f "$file" ] || continue
	cp "$file" "$stage/" || { say "FAIL: copy failed for $file"; exit 6; }
done
verify_bundle "$stage" || { say "FAIL: staged copy failed; the installed plugin was not touched"; exit 6; }
chmod 755 "$stage"
if [ -d "$target" ]; then
	mv "$target" "$old" || { say "FAIL: cannot move the old install aside"; exit 6; }
fi
if ! mv "$stage" "$target"; then
	[ -d "$old" ] && mv "$old" "$target"
	say "FAIL: swap failed; previous install restored"
	exit 6
fi
rm -rf "$old"

say ""
say "Installed (goal + cron + per-turn hook). Restart the client."
say ""
say "Record in the instance's references/repo-map.md:"
say "  Goals | goal/cron=installed | $target | green"
say "Rollback: reinstall from the skill source (e.g. git checkout <rev> -- the bundle, then --yes --force), or delete $target; restart either way."
exit 0
