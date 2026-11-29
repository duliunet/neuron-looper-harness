#!/usr/bin/env bash
# spec-lock.sh — advisory per-spec session lock (skeleton v61).
#
# Advisory, never enforced: it does not block reading or editing a spec. It
# records which session is working on which spec so the entry pack injects that
# session's spec and refuses another live session's claim. `status`, `gc` and
# `--force` are the human escape hatches; a normal close or a session end
# releases the lock, an abandoned one expires by TTL.
#
# Usage:
#   spec-lock.sh acquire <spec> [--prefix P] [--owner O] [--ttl S] [--force]
#   spec-lock.sh release <spec> [--owner O] [--force]
#   spec-lock.sh heartbeat <spec> [--owner O] [--ttl S]
#   spec-lock.sh status [--prefix P] [--json] [--docs D]
#   spec-lock.sh gc [--prefix P] [--docs D]
#   spec-lock.sh prune [--prefix P] [--docs D]   # alias of gc
#
# Owner: --owner > OPENCODE_SESSION_ID > NEURON_LOOPER_SESSION > <host>:<pid>.
# Lock file: <spec-dir>/.spec-locks/<spec-stem>.json
#   owner · specPath · prefix · updatedAt (ms) · expiresAt (ms) · pid · host
# Default TTL: 1800 s (max 604800 s = 7 days). One owner per spec; same owner renews; an expired lock is
# taken over; --force takes over a live one.
#
# Exit: 0 ok · 1 error · 2 usage · 3 held by another owner · 4 no lock

set -u

DEFAULT_TTL=1800
MAX_TTL=604800 # 7 days
LOCK_DIR_NAME=.spec-locks

usage() {
	cat <<'USAGE'
usage:
  spec-lock.sh acquire <spec> [--prefix P] [--owner O] [--ttl S] [--force]
  spec-lock.sh release <spec> [--owner O] [--force]
  spec-lock.sh heartbeat <spec> [--owner O] [--ttl S]
  spec-lock.sh status [--prefix P] [--json] [--docs D]
  spec-lock.sh gc [--prefix P] [--docs D]
  spec-lock.sh prune [--prefix P] [--docs D]   # alias of gc

advisory lock at <spec-dir>/.spec-locks/<spec-stem>.json
owner: --owner > OPENCODE_SESSION_ID > NEURON_LOOPER_SESSION > <host>:<pid>
exit: 0 ok · 1 error · 2 usage · 3 held by another owner · 4 no lock
USAGE
	exit 2
}

say() { printf '%s\n' "$*"; }
die() {
	say "$*" >&2
	exit 1
}

command=${1:-}
[ -n "$command" ] || usage
case "$command" in
acquire | release | heartbeat | status | gc | prune) shift ;;
-h | --help | help) usage ;;
*) say "unknown command: $command" >&2; usage ;;
esac

spec=""
prefix=""
owner=""
ttl=""
docs=""
force=0
as_json=0

while [ $# -gt 0 ]; do
	case "$1" in
	--prefix) prefix=${2:-}; shift 2 ;;
	--owner) owner=${2:-}; shift 2 ;;
	--ttl) ttl=${2:-}; shift 2 ;;
	--docs) docs=${2:-}; shift 2 ;;
	--force) force=1; shift ;;
	--json) as_json=1; shift ;;
	-h | --help) usage ;;
	-*) say "unknown option: $1" >&2; usage ;;
	*)
		if [ -z "$spec" ]; then
			spec=$1
			shift
		else
			say "unexpected argument: $1" >&2
			usage
		fi
		;;
	esac
done

now_ms() {
	local ms
	ms=$(date +%s%3N 2>/dev/null || true)
	case "$ms" in
	'' | *[!0-9]*) ms=$(($(date +%s) * 1000)) ;;
	esac
	printf '%s' "$ms"
}

host_name() {
	local h=${HOSTNAME:-}
	[ -n "$h" ] || h=$(hostname 2>/dev/null || true)
	printf '%s' "${h:-unknown}"
}

resolve_owner() {
	if [ -n "$owner" ]; then
		:
	elif [ -n "${OPENCODE_SESSION_ID:-}" ]; then
		owner=$OPENCODE_SESSION_ID
	elif [ -n "${NEURON_LOOPER_SESSION:-}" ]; then
		owner=$NEURON_LOOPER_SESSION
	else
		owner="$(host_name):$$"
	fi
	# Read back with a plain sed (lock_field), so only JSON-safe characters are allowed.
	case "$owner" in
	*[!A-Za-z0-9._:@/+-]*) die "FAIL: owner may use only letters, digits and . _ : @ / + - (got: $owner)" ;;
	esac
}

json_escape() {
	local s=$1
	s=${s//\\/\\\\}
	s=${s//\"/\\\"}
	printf '%s' "$s"
}

# One-line JSON written by write_lock, so a plain sed read is exact enough for
# the fields the CLI consumes (owner / prefix / timestamps / pid / host).
lock_field() {
	sed -n "s/.*\"$2\":\"\([^\"]*\)\".*/\1/p" "$1" | head -n 1
}

lock_number() {
	sed -n "s/.*\"$2\":\([0-9][0-9]*\).*/\1/p" "$1" | head -n 1
}

lock_parts() {
	local path=$1
	spec_abs=$(cd "$(dirname "$path")" 2>/dev/null && pwd)/$(basename "$path")
	[ -f "$spec_abs" ] || die "FAIL: spec not found: $path"
	case "$spec_abs" in *[[:cntrl:]]*) die "FAIL: spec path contains a control character: $path" ;; esac
	lock_dir=$(dirname "$spec_abs")/$LOCK_DIR_NAME
	local stem
	stem=$(basename "$spec_abs")
	stem=${stem%.[mM][dD]}
	lock_file=$lock_dir/$stem.json
	if [ -z "$prefix" ]; then
		prefix=$(basename "$(dirname "$spec_abs")")
	fi
	[ -n "$prefix" ] || die "FAIL: cannot derive a prefix for $spec_abs"
}

ttl_seconds() {
	local raw=${1:-}
	[ -n "$raw" ] || raw=$DEFAULT_TTL
	case "$raw" in
	'' | *[!0-9]* | 0*) die "FAIL: --ttl must be a positive integer (seconds)" ;;
	esac
	# length first, so a huge number cannot wrap around before the comparison
	[ ${#raw} -le ${#MAX_TTL} ] && [ "$raw" -le "$MAX_TTL" ] || die "FAIL: --ttl must be at most $MAX_TTL seconds (7 days)"
	printf '%s' "$raw"
}

write_lock() {
	local file=$1 now=$2 expires=$3 lock_owner=$4 lock_pid=$5 lock_host=$6
	mkdir -p "$(dirname "$file")" || die "FAIL: cannot create $(dirname "$file")"
	local tmp="$file.tmp.$$"
	printf '{"owner":"%s","specPath":"%s","prefix":"%s","updatedAt":%s,"expiresAt":%s,"pid":%s,"host":"%s"}\n' \
		"$(json_escape "$lock_owner")" \
		"$(json_escape "$spec_abs")" \
		"$(json_escape "$prefix")" \
		"$now" "$expires" "$lock_pid" \
		"$(json_escape "$lock_host")" >"$tmp" || die "FAIL: cannot write $tmp"
	mv -f "$tmp" "$file" || die "FAIL: cannot rename into $file"
}

find_docs() {
	if [ -n "$docs" ]; then
		[ -d "$docs" ] || die "FAIL: docs directory not found: $docs"
		printf '%s' "$docs"
		return 0
	fi
	if [ -d "$PWD/.vscode/docs" ]; then
		printf '%s' "$PWD/.vscode/docs"
		return 0
	fi
	if [ "$(basename "$PWD")" = docs ] && [ "$(basename "$(dirname "$PWD")")" = .vscode ]; then
		printf '%s' "$PWD"
		return 0
	fi
	local dir=$PWD
	while [ "$dir" != "/" ]; do
		dir=$(dirname "$dir")
		if [ -d "$dir/.vscode/docs" ]; then
			printf '%s' "$dir/.vscode/docs"
			return 0
		fi
	done
	return 1
}

list_lock_files() {
	local root=$1
	[ -d "$root" ] || return 0
	find "$root" -mindepth 3 -type f -name '*.json' -path "*/$LOCK_DIR_NAME/*" 2>/dev/null | sort
}

case "$command" in
acquire)
	[ -n "$spec" ] || usage
	resolve_owner
	lock_parts "$spec"
	ttl_s=$(ttl_seconds "$ttl") || exit 1
	now=$(now_ms)
	expires=$((now + ttl_s * 1000))
	state=acquired
	if [ -f "$lock_file" ]; then
		current=$(lock_field "$lock_file" owner)
		current_exp=$(lock_number "$lock_file" expiresAt)
		[ -n "$current_exp" ] || current_exp=0
		if [ -n "$current" ] && [ "$current" != "$owner" ]; then
			if [ "$current_exp" -gt "$now" ]; then
				if [ "$force" -eq 0 ]; then
					say "LOCKED: $spec_abs is held by owner=$current (expires in $(((current_exp - now) / 1000))s)"
					say "Use --force to take it over, or wait for the TTL."
					exit 3
				fi
				state=forced
			else
				state=stale-takeover
			fi
		elif [ -n "$current" ]; then
			state=renewed
		fi
	fi
	write_lock "$lock_file" "$now" "$expires" "$owner" "$$" "$(host_name)"
	say "$(printf '%s' "$state" | tr '[:lower:]' '[:upper:]'): $spec_abs"
	say "owner=$owner ttl=${ttl_s}s lock=$lock_file"
	;;

release)
	[ -n "$spec" ] || usage
	resolve_owner
	lock_parts "$spec"
	[ -f "$lock_file" ] || {
		say "NO LOCK: $spec_abs"
		exit 4
	}
	current=$(lock_field "$lock_file" owner)
	if [ -n "$current" ] && [ "$current" != "$owner" ] && [ "$force" -eq 0 ]; then
		say "REFUSED: $spec_abs is held by owner=$current (use --owner $current or --force)"
		exit 3
	fi
	rm -f "$lock_file" || die "FAIL: cannot remove $lock_file"
	rmdir "$lock_dir" 2>/dev/null || true
	say "RELEASED: $spec_abs (owner=${current:-unknown})"
	;;

heartbeat)
	[ -n "$spec" ] || usage
	resolve_owner
	lock_parts "$spec"
	[ -f "$lock_file" ] || {
		say "NO LOCK: $spec_abs"
		exit 4
	}
	current=$(lock_field "$lock_file" owner)
	[ -n "$current" ] || die "FAIL: malformed lock $lock_file"
	if [ "$current" != "$owner" ] && [ "$force" -eq 0 ]; then
		say "REFUSED: $spec_abs is held by owner=$current (use --owner $current or --force)"
		exit 3
	fi
	now=$(now_ms)
	old_updated=$(lock_number "$lock_file" updatedAt)
	old_expires=$(lock_number "$lock_file" expiresAt)
	old_pid=$(lock_number "$lock_file" pid)
	[ -n "$old_pid" ] || old_pid=0
	old_host=$(lock_field "$lock_file" host)
	[ -n "$old_host" ] || old_host=unknown
	lease_ms=$(((${old_expires:-0}) - (${old_updated:-0})))
	if [ -n "$ttl" ]; then
		ttl_s=$(ttl_seconds "$ttl") || exit 1
		lease_ms=$((ttl_s * 1000))
	elif [ "$lease_ms" -le 0 ]; then
		lease_ms=$((DEFAULT_TTL * 1000))
	fi
	write_lock "$lock_file" "$now" "$((now + lease_ms))" "$current" "$old_pid" "$old_host"
	say "RENEWED: $spec_abs"
	say "owner=$current lease=$((lease_ms / 1000))s lock=$lock_file"
	;;

status)
	root=$(find_docs) || {
		if [ "$as_json" -eq 1 ]; then
			printf '{"now":%s,"locks":[]}\n' "$(now_ms)"
		else
			say "no locks (no .vscode/docs found)"
		fi
		exit 0
	}
	now=$(now_ms)
	first=1
	[ "$as_json" -eq 1 ] && printf '{"now":%s,"docs":"%s","locks":[' "$now" "$(json_escape "$root")"
	while IFS= read -r file; do
		[ -n "$file" ] || continue
		lock_prefix=$(lock_field "$file" prefix)
		[ -n "$lock_prefix" ] || lock_prefix=$(basename "$(dirname "$(dirname "$file")")")
		if [ -n "$prefix" ] && [ "$prefix" != "$lock_prefix" ]; then
			continue
		fi
		lock_owner=$(lock_field "$file" owner)
		[ -n "$lock_owner" ] || continue
		lock_expires=$(lock_number "$file" expiresAt)
		[ -n "$lock_expires" ] || lock_expires=0
		if [ "$lock_expires" -le "$now" ]; then
			state=expired
			left=0
		else
			state=active
			left=$(((lock_expires - now) / 1000))
		fi
		if [ "$as_json" -eq 1 ]; then
			[ "$first" -eq 1 ] || printf ','
			first=0
			printf '{"lockPath":"%s","prefix":"%s","state":"%s","expired":%s,"lock":%s}' \
				"$(json_escape "$file")" "$(json_escape "$lock_prefix")" "$state" \
				"$([ "$state" = expired ] && echo true || echo false)" \
				"$(cat "$file" 2>/dev/null || echo '{}')"
		else
			printf '%-14s %-8s %-8s %-24s %s\n' "$lock_prefix" "$state" "${left}s" "$lock_owner" \
				"$(lock_field "$file" specPath)"
		fi
	done <<EOF
$(list_lock_files "$root")
EOF
	if [ "$as_json" -eq 1 ]; then
		printf ']}\n'
	else
		say ""
		say "docs: $root"
	fi
	;;

gc | prune)
	root=$(find_docs) || {
		say "nothing to collect (no .vscode/docs found)"
		exit 0
	}
	now=$(now_ms)
	removed=0
	while IFS= read -r file; do
		[ -n "$file" ] || continue
		lock_prefix=$(lock_field "$file" prefix)
		[ -n "$lock_prefix" ] || lock_prefix=$(basename "$(dirname "$(dirname "$file")")")
		if [ -n "$prefix" ] && [ "$prefix" != "$lock_prefix" ]; then
			continue
		fi
		[ -n "$(lock_field "$file" owner)" ] || continue # not a lock this script wrote: never delete it
		lock_expires=$(lock_number "$file" expiresAt)
		[ -n "$lock_expires" ] || lock_expires=0
		[ "$lock_expires" -le "$now" ] || continue
		rm -f "$file" || die "FAIL: cannot remove $file"
		rmdir "$(dirname "$file")" 2>/dev/null || true
		say "REMOVED: $file"
		removed=$((removed + 1))
	done <<EOF
$(list_lock_files "$root")
EOF
	say "collected $removed expired lock(s) under $root"
	;;
esac

exit 0
