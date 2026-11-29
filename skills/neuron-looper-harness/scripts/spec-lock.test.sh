#!/usr/bin/env bash
# spec-lock.test.sh — self-test for scripts/spec-lock.sh (skeleton v61).
#
# Throwaway workspace under $TMPDIR; exercises acquire / duplicate / stale /
# force / heartbeat / release / status / gc / prune / owner resolution. Prints one line
# per check and exits non-zero on the first failure.
set -u

SCRIPT=$(cd "$(dirname "$0")" && pwd)/spec-lock.sh
[ -x "$SCRIPT" ] || {
	echo "FAIL: $SCRIPT is not executable" >&2
	exit 1
}

ROOT=$(mktemp -d "${TMPDIR:-/tmp}/spec-lock-test.XXXXXX") || exit 1
trap 'rm -rf "$ROOT"' EXIT
DOCS=$ROOT/.vscode/docs
LOCKA=$DOCS/demo/.spec-locks/spec-a.json
LOCKB=$DOCS/demo/.spec-locks/spec-b.json
mkdir -p "$DOCS/demo" "$DOCS/other" || exit 1
printf '# spec a\n' >"$DOCS/demo/spec-a.md"
printf '# spec b\n' >"$DOCS/demo/spec-b.md"
printf '# spec c\n' >"$DOCS/other/spec-c.md"

checks=0
fail() {
	echo "FAIL: $*" >&2
	exit 1
}
pass() {
	checks=$((checks + 1))
	echo "ok: $*"
}
run() {
	(cd "$ROOT" && "$SCRIPT" "$@")
}
field() {
	sed -n "s/.*\"$2\":\"\([^\"]*\)\".*/\1/p" "$1" | head -n 1
}
number() {
	sed -n "s/.*\"$2\":\([0-9][0-9]*\).*/\1/p" "$1" | head -n 1
}

# 1. acquire creates the lock with every documented field.
run acquire .vscode/docs/demo/spec-a.md --owner ses_1 --ttl 60 >/dev/null || fail "acquire"
[ -f "$LOCKA" ] || fail "lock file was not created"
[ "$(field "$LOCKA" owner)" = "ses_1" ] || fail "owner field"
[ "$(field "$LOCKA" prefix)" = "demo" ] || fail "prefix field"
[ "$(field "$LOCKA" specPath)" = "$DOCS/demo/spec-a.md" ] || fail "specPath field"
[ -n "$(number "$LOCKA" updatedAt)" ] || fail "updatedAt field"
[ "$(number "$LOCKA" expiresAt)" -gt "$(number "$LOCKA" updatedAt)" ] || fail "expiresAt must follow updatedAt"
[ -n "$(number "$LOCKA" pid)" ] || fail "pid field"
[ -n "$(field "$LOCKA" host)" ] || fail "host field"
pass "acquire writes owner/specPath/prefix/timestamps/pid/host"

# 2. A live lock refuses another owner and is left untouched.
run acquire .vscode/docs/demo/spec-a.md --owner ses_2 >/dev/null 2>&1
[ "$?" -eq 3 ] || fail "duplicate acquire must exit 3"
[ "$(field "$LOCKA" owner)" = "ses_1" ] || fail "a refused acquire must not rewrite the lock"
pass "duplicate acquire is refused (exit 3) and the holder is unchanged"

# 3. The same owner renews.
run acquire .vscode/docs/demo/spec-a.md --owner ses_1 >/dev/null || fail "renew by owner"
[ "$(field "$LOCKA" owner)" = "ses_1" ] || fail "renew changed the owner"
pass "the same owner renews"

# 4. An expired lock is taken over without --force.
sed -i 's/"expiresAt":[0-9]*/"expiresAt":1/' "$LOCKA"
run acquire .vscode/docs/demo/spec-a.md --owner ses_2 >/dev/null || fail "stale takeover"
[ "$(field "$LOCKA" owner)" = "ses_2" ] || fail "stale lock was not taken over"
pass "an expired lock is taken over"

# 5. --force takes over a live lock.
run acquire .vscode/docs/demo/spec-a.md --owner ses_3 --force >/dev/null || fail "force takeover"
[ "$(field "$LOCKA" owner)" = "ses_3" ] || fail "force did not take over"
pass "--force takes over a live lock"

# 6. heartbeat renews with the original lease.
run acquire .vscode/docs/demo/spec-a.md --owner ses_3 --ttl 120 >/dev/null || fail "renew with ttl"
before=$(number "$LOCKA" expiresAt)
sleep 0.05
run heartbeat .vscode/docs/demo/spec-a.md --owner ses_3 >/dev/null || fail "heartbeat"
after=$(number "$LOCKA" expiresAt)
[ "$after" -gt "$before" ] || fail "heartbeat did not extend expiresAt"
lease=$((after - $(number "$LOCKA" updatedAt)))
[ "$lease" -ge 110000 ] && [ "$lease" -le 130000 ] || fail "heartbeat changed the lease (${lease}ms)"
pass "heartbeat renews with the original lease"

# 7. heartbeat and release refuse a different owner.
run heartbeat .vscode/docs/demo/spec-a.md --owner ses_9 >/dev/null 2>&1
[ "$?" -eq 3 ] || fail "heartbeat by another owner must exit 3"
run release .vscode/docs/demo/spec-a.md --owner ses_9 >/dev/null 2>&1
[ "$?" -eq 3 ] || fail "release by another owner must exit 3"
[ -f "$LOCKA" ] || fail "a refused release must keep the lock"
pass "heartbeat and release refuse another owner"

# 8. Owner resolution order: --owner > OPENCODE_SESSION_ID > NEURON_LOOPER_SESSION.
(
	cd "$ROOT" && env -u OPENCODE_SESSION_ID -u NEURON_LOOPER_SESSION OPENCODE_SESSION_ID=env_ses \
		"$SCRIPT" acquire .vscode/docs/demo/spec-b.md >/dev/null
) || fail "acquire with OPENCODE_SESSION_ID"
[ "$(field "$LOCKB" owner)" = "env_ses" ] || fail "OPENCODE_SESSION_ID owner"
(
	cd "$ROOT" && env -u OPENCODE_SESSION_ID NEURON_LOOPER_SESSION=alt_ses \
		"$SCRIPT" acquire .vscode/docs/demo/spec-b.md --force >/dev/null
) || fail "acquire with NEURON_LOOPER_SESSION"
[ "$(field "$LOCKB" owner)" = "alt_ses" ] || fail "NEURON_LOOPER_SESSION owner"
(
	cd "$ROOT" && env OPENCODE_SESSION_ID=env_ses NEURON_LOOPER_SESSION=alt_ses \
		"$SCRIPT" acquire .vscode/docs/demo/spec-b.md --owner explicit --force >/dev/null
) || fail "acquire with --owner"
[ "$(field "$LOCKB" owner)" = "explicit" ] || fail "--owner must win"
pass "owner resolution is --owner > OPENCODE_SESSION_ID > NEURON_LOOPER_SESSION"

# 9. status lists live and expired locks; --prefix filters.
sed -i 's/"expiresAt":[0-9]*/"expiresAt":1/' "$LOCKA"
run acquire .vscode/docs/other/spec-c.md --owner ses_c --ttl 60 >/dev/null || fail "acquire other prefix"
status=$(run status --json) || fail "status --json"
case "$status" in *'"state":"active"'*) ;; *) fail "status missed the active lock" ;; esac
case "$status" in *'"state":"expired"'*) ;; *) fail "status missed the expired lock" ;; esac
case "$status" in *'.spec-locks/spec-a.json'*) ;; *) fail "status missed spec-a" ;; esac
case "$status" in *'.spec-locks/spec-c.json'*) ;; *) fail "status missed spec-c" ;; esac
filtered=$(run status --prefix other --json) || fail "status --prefix"
case "$filtered" in *'.spec-locks/spec-c.json'*) ;; *) fail "prefix filter dropped the wanted lock" ;; esac
case "$filtered" in *'.spec-locks/spec-a.json'*) fail "prefix filter leaked another prefix" ;; esac
pass "status reports active/expired and honours --prefix"

# 10. gc removes only expired locks.
run gc >/dev/null || fail "gc"
[ ! -f "$LOCKA" ] || fail "gc kept the expired lock"
[ -f "$LOCKB" ] || fail "gc removed a live lock"
[ -f "$DOCS/other/.spec-locks/spec-c.json" ] || fail "gc removed another prefix's live lock"
pass "gc removes only expired locks"

# 10b. prune is an alias of gc (removes only expired).
run acquire .vscode/docs/demo/spec-a.md --owner ses_prune --ttl 1 >/dev/null || fail "acquire for prune"
sleep 2
run prune >/dev/null || fail "prune"
[ ! -f "$LOCKA" ] || fail "prune kept the expired lock"
[ -f "$LOCKB" ] || fail "prune removed a live lock"
pass "prune aliases gc"

# 11. release removes the lock; a second release reports no lock.
run release .vscode/docs/demo/spec-b.md --owner explicit >/dev/null || fail "release"
[ -f "$LOCKB" ] && fail "release left the lock behind"
run release .vscode/docs/demo/spec-b.md --owner explicit >/dev/null 2>&1
[ "$?" -eq 4 ] || fail "release without a lock must exit 4"
pass "release removes the lock and reports a missing one (exit 4)"

# 12. --force release removes another owner's lock; a missing spec is an error.
run acquire .vscode/docs/demo/spec-a.md --owner ses_x --ttl 60 >/dev/null || fail "re-acquire"
run release .vscode/docs/demo/spec-a.md --owner someone_else --force >/dev/null || fail "force release"
[ -f "$LOCKA" ] && fail "force release left the lock"
run acquire .vscode/docs/demo/absent.md --owner ses_x >/dev/null 2>&1
[ "$?" -eq 1 ] || fail "acquire on a missing spec must exit 1"
pass "--force release works; a missing spec is a hard error"

# 13. a bad --ttl aborts (N2), the cap is 7 days, and a huge number cannot wrap around.
for bad in abc 0 060 604801 9223372036854775807 99999999999999999999; do
	run acquire .vscode/docs/demo/spec-a.md --owner ses_t --ttl "$bad" >/dev/null 2>&1
	[ "$?" -eq 1 ] || fail "--ttl $bad must exit 1"
	[ -f "$LOCKA" ] && fail "--ttl $bad still wrote a lock"
done
run acquire .vscode/docs/demo/spec-a.md --owner ses_t --ttl 604800 >/dev/null || fail "--ttl at the cap"
run heartbeat .vscode/docs/demo/spec-a.md --owner ses_t --ttl abc >/dev/null 2>&1
[ "$?" -eq 1 ] || fail "heartbeat --ttl abc must exit 1"
run release .vscode/docs/demo/spec-a.md --owner ses_t >/dev/null || fail "release after ttl checks"
pass "--ttl is validated (1..604800) and a bad value writes nothing"

# 14. an owner that would not read back from JSON is refused; the default owner still works.
for bad in 'a"b' 'a\b' "$(printf 'a\tb')"; do
	run acquire .vscode/docs/demo/spec-a.md --owner "$bad" >/dev/null 2>&1
	[ "$?" -eq 1 ] || fail "owner $bad must be refused"
	[ -f "$LOCKA" ] && fail "owner $bad still wrote a lock"
done
(cd "$ROOT" && env -u OPENCODE_SESSION_ID -u NEURON_LOOPER_SESSION "$SCRIPT" acquire .vscode/docs/demo/spec-a.md >/dev/null) || fail "default host:pid owner"
run release .vscode/docs/demo/spec-a.md --force >/dev/null || fail "release default owner"
pass "owner is limited to JSON-safe characters"

# 15. a lock beside a nested spec is visible to status and gc.
mkdir -p "$DOCS/demo/sub"
printf '# nested\n' >"$DOCS/demo/sub/spec-n.md"
run acquire .vscode/docs/demo/sub/spec-n.md --owner ses_n --ttl 1 >/dev/null || fail "acquire nested"
run status | grep -q 'spec-n.md' || fail "status misses the nested lock"
sleep 2
run gc | grep -q 'REMOVED' || fail "gc misses the expired nested lock"
[ ! -f "$DOCS/demo/sub/.spec-locks/spec-n.json" ] || fail "gc left the expired nested lock file"
pass "nested spec locks are listed and collected"

# 16. a spec path with a control character is refused.
printf '# tab\n' >"$DOCS/demo/spec-$(printf '\t')t.md"
run acquire ".vscode/docs/demo/spec-$(printf '\t')t.md" --owner ses_cc >/dev/null 2>&1
[ "$?" -eq 1 ] || fail "a spec path with a tab must exit 1"
pass "spec path with a control character is refused"

# 17. gc never deletes JSON it did not write (outside a .spec-locks/ dir, or with no owner).
mkdir -p "$DOCS/demo/notes" "$DOCS/demo/.spec-locks"
printf '{"expiresAt": 1}\n' >"$DOCS/demo/notes/my.spec-locks.json"
printf '{"expiresAt": 1}\n' >"$DOCS/demo/.spec-locks/hand-made.json"
run gc >/dev/null || fail "gc with foreign json"
[ -f "$DOCS/demo/notes/my.spec-locks.json" ] || fail "gc deleted a json outside .spec-locks/"
[ -f "$DOCS/demo/.spec-locks/hand-made.json" ] || fail "gc deleted an ownerless json"
pass "gc keeps json that is not a lock"

echo "PASS: $checks checks"
