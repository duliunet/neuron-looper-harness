#!/usr/bin/env python3
"""spec-lock.py — advisory per-spec session lock (optional; Python 3.8+ standard library, any OS).

Only needed when several agent sessions may work in one workspace at the same time. Advisory,
never enforced: it does not block reading or editing a spec. It records which session is working
on which spec so the OpenCode entry pack injects that session's spec and refuses another live
session's claim. `status`, `gc` and `--force` are the human escape hatches; a normal close or a
session end releases the lock, an abandoned one expires by TTL.

Usage:
  spec-lock.py acquire <spec> [--prefix P] [--owner O] [--ttl S] [--force]
  spec-lock.py release <spec> [--owner O] [--force]
  spec-lock.py heartbeat <spec> [--owner O] [--ttl S] [--force]
  spec-lock.py status [--prefix P] [--json] [--docs D]
  spec-lock.py gc [--prefix P] [--docs D]
  spec-lock.py prune [--prefix P] [--docs D]   # alias of gc

Owner: --owner > NEURON_LOOPER_SESSION > OPENCODE_SESSION_ID > <host>:<pid>.
Lock file: <spec-dir>/.spec-locks/<spec-stem>.json
  owner · specPath · prefix · updatedAt (ms) · expiresAt (ms) · pid · host
Default TTL: 1800 s (max 604800 s = 7 days). One owner per spec; same owner renews; an expired lock is
taken over; --force takes over a live one.

Exit: 0 ok · 1 error · 2 usage · 3 held by another owner · 4 no lock
"""
import fnmatch
import json
import os
import re
import socket
import sys
import time

DEFAULT_TTL = 1800
MAX_TTL = 604800  # 7 days
LOCK_DIR_NAME = ".spec-locks"
OWNER_RE = re.compile(r"[A-Za-z0-9._:@/+-]+")
USAGE = """usage:
  spec-lock.py acquire <spec> [--prefix P] [--owner O] [--ttl S] [--force]
  spec-lock.py release <spec> [--owner O] [--force]
  spec-lock.py heartbeat <spec> [--owner O] [--ttl S] [--force]
  spec-lock.py status [--prefix P] [--json] [--docs D]
  spec-lock.py gc [--prefix P] [--docs D]
  spec-lock.py prune [--prefix P] [--docs D]   # alias of gc

advisory lock at <spec-dir>/.spec-locks/<spec-stem>.json
owner: --owner > NEURON_LOOPER_SESSION > OPENCODE_SESSION_ID > <host>:<pid>
exit: 0 ok · 1 error · 2 usage · 3 held by another owner · 4 no lock"""


class Exit(Exception):
    def __init__(self, code, message="", to_stderr=False):
        Exception.__init__(self, message)
        self.code, self.message, self.to_stderr = code, message, to_stderr


def usage(note=""):
    if note:
        print(note, file=sys.stderr)
    raise Exit(2, USAGE)


def die(message):
    raise Exit(1, message, to_stderr=True)


def now_ms():
    return int(time.time() * 1000)


def host_name():
    return os.environ.get("HOSTNAME") or socket.gethostname() or "unknown"


def to_json(value):
    """One-line JSON in the lock file's own style (no spaces, UTF-8 kept); control characters are escaped."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def read_lock(path):
    """The lock's fields, or {} when the file is unreadable or not a JSON object."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def text_field(lock, key):
    v = lock.get(key)
    return v if isinstance(v, str) else ""


def number_field(lock, key):
    v = lock.get(key)
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def current_dir():
    """The shell's logical working directory when it is the real one (keeps symlinked paths as typed)."""
    cwd = os.getcwd()
    pwd = "" if os.name == "nt" else os.environ.get("PWD", "")  # Windows: $PWD may lack the drive
    try:
        if pwd and os.path.isabs(pwd) and os.path.samefile(pwd, cwd):
            return pwd
    except OSError:
        pass
    return cwd


def absolute(path):
    return os.path.normpath(os.path.join(current_dir(), path))


class Lock:
    def __init__(self, opts):
        self.opts = opts
        self.owner = ""
        self.prefix = opts["prefix"]

    def resolve_owner(self):
        owner = self.opts["owner"] or os.environ.get("NEURON_LOOPER_SESSION", "") \
            or os.environ.get("OPENCODE_SESSION_ID", "") or "%s:%d" % (host_name(), os.getpid())
        if not OWNER_RE.fullmatch(owner):
            die("FAIL: owner may use only letters, digits and . _ : @ / + - (got: %s)" % owner)
        self.owner = owner

    def parts(self, path):
        spec_abs = os.path.join(absolute(os.path.dirname(path) or "."), os.path.basename(path))
        if not os.path.isfile(spec_abs):
            die("FAIL: spec not found: %s" % path)
        if any(ord(c) < 32 or ord(c) == 127 for c in spec_abs):
            die("FAIL: spec path contains a control character: %s" % path)
        self.spec_abs = spec_abs
        self.lock_dir = os.path.join(os.path.dirname(spec_abs), LOCK_DIR_NAME)
        stem = os.path.basename(spec_abs)
        if stem.lower().endswith(".md"):
            stem = stem[:-3]
        self.lock_file = os.path.join(self.lock_dir, stem + ".json")
        if not self.prefix:
            self.prefix = os.path.basename(os.path.dirname(spec_abs))
        if not self.prefix:
            die("FAIL: cannot derive a prefix for %s" % spec_abs)

    def write(self, now, expires, owner, pid, host):
        try:
            os.makedirs(self.lock_dir, exist_ok=True)
        except OSError:
            die("FAIL: cannot create %s" % self.lock_dir)
        tmp = "%s.tmp.%d" % (self.lock_file, os.getpid())
        line = to_json({"owner": owner, "specPath": self.spec_abs, "prefix": self.prefix, "updatedAt": now,
                        "expiresAt": expires, "pid": pid, "host": host}) + "\n"
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(line)
            os.replace(tmp, self.lock_file)  # atomic on POSIX and Windows
        except OSError:
            try:
                os.remove(tmp)  # leave no .tmp file behind (it would keep the lock dir from being removed)
            except OSError:
                pass
            die("FAIL: cannot write %s" % self.lock_file)


def ttl_seconds(raw):
    raw = raw or str(DEFAULT_TTL)
    if not re.fullmatch(r"[1-9][0-9]*", raw):
        die("FAIL: --ttl must be a positive integer (seconds)")
    if len(raw) > len(str(MAX_TTL)) or int(raw) > MAX_TTL:  # length first: int() of a huge string can raise
        die("FAIL: --ttl must be at most %d seconds (7 days)" % MAX_TTL)
    return int(raw)


def find_docs(docs):
    if docs:
        if not os.path.isdir(docs):
            die("FAIL: docs directory not found: %s" % docs)
        return docs
    here = current_dir()
    if os.path.isdir(os.path.join(here, ".vscode", "docs")):
        return os.path.join(here, ".vscode", "docs")
    if os.path.basename(here) == "docs" and os.path.basename(os.path.dirname(here)) == ".vscode":
        return here
    d = here
    while os.path.dirname(d) != d:
        d = os.path.dirname(d)
        if os.path.isdir(os.path.join(d, ".vscode", "docs")):
            return os.path.join(d, ".vscode", "docs")
    return None


def list_lock_files(root):
    """Every *.json under a .spec-locks/ directory at depth >= 3 below root (regular files only), sorted."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if (name.endswith(".json") and rel.count("/") >= 2 and not os.path.islink(path)
                    and fnmatch.fnmatchcase(path.replace(os.sep, "/"), "*/%s/*" % LOCK_DIR_NAME)):
                found.append(path)
    return sorted(found)


def lock_prefix(path, lock):
    return text_field(lock, "prefix") or os.path.basename(os.path.dirname(os.path.dirname(path)))


def cmd_acquire(lk, opts):
    lk.resolve_owner()
    lk.parts(opts["spec"])
    ttl = ttl_seconds(opts["ttl"])
    now = now_ms()
    state = "acquired"
    if os.path.isfile(lk.lock_file):
        cur = read_lock(lk.lock_file)
        current, current_exp = text_field(cur, "owner"), number_field(cur, "expiresAt") or 0
        if current and current != lk.owner:
            if current_exp > now:
                if not opts["force"]:
                    print("LOCKED: %s is held by owner=%s (expires in %ds)" % (lk.spec_abs, current, (current_exp - now) // 1000))
                    print("Use --force to take it over, or wait for the TTL.")
                    return 3
                state = "forced"
            else:
                state = "stale-takeover"
        elif current:
            state = "renewed"
    lk.write(now, now + ttl * 1000, lk.owner, os.getpid(), host_name())
    print("%s: %s" % (state.upper(), lk.spec_abs))
    print("owner=%s ttl=%ds lock=%s" % (lk.owner, ttl, lk.lock_file))
    return 0


def held_by_other(lk, current, force):
    if current and current != lk.owner and not force:
        print("REFUSED: %s is held by owner=%s (use --owner %s or --force)" % (lk.spec_abs, current, current))
        return True
    return False


def cmd_release(lk, opts):
    lk.resolve_owner()
    lk.parts(opts["spec"])
    if not os.path.isfile(lk.lock_file):
        print("NO LOCK: %s" % lk.spec_abs)
        return 4
    current = text_field(read_lock(lk.lock_file), "owner")
    if held_by_other(lk, current, opts["force"]):
        return 3
    try:
        os.remove(lk.lock_file)
    except OSError:
        die("FAIL: cannot remove %s" % lk.lock_file)
    try:
        os.rmdir(lk.lock_dir)
    except OSError:
        pass
    print("RELEASED: %s (owner=%s)" % (lk.spec_abs, current or "unknown"))
    return 0


def cmd_heartbeat(lk, opts):
    lk.resolve_owner()
    lk.parts(opts["spec"])
    if not os.path.isfile(lk.lock_file):
        print("NO LOCK: %s" % lk.spec_abs)
        return 4
    cur = read_lock(lk.lock_file)
    current = text_field(cur, "owner")
    if not current:
        die("FAIL: malformed lock %s" % lk.lock_file)
    if held_by_other(lk, current, opts["force"]):
        return 3
    now = now_ms()
    lease = (number_field(cur, "expiresAt") or 0) - (number_field(cur, "updatedAt") or 0)
    if opts["ttl"]:
        lease = ttl_seconds(opts["ttl"]) * 1000
    elif lease <= 0:
        lease = DEFAULT_TTL * 1000
    lk.write(now, now + lease, current, number_field(cur, "pid") or 0, text_field(cur, "host") or "unknown")
    print("RENEWED: %s" % lk.spec_abs)
    print("owner=%s lease=%ds lock=%s" % (current, lease // 1000, lk.lock_file))
    return 0


def matching_locks(root, prefix):
    for path in list_lock_files(root):
        lock = read_lock(path)
        p = lock_prefix(path, lock)
        if prefix and prefix != p:
            continue
        if not text_field(lock, "owner"):
            continue  # not a lock this tool wrote
        yield path, lock, p


def cmd_status(opts):
    root = find_docs(opts["docs"])
    if root is None:
        print('{"now":%d,"locks":[]}' % now_ms() if opts["json"] else "no locks (no .vscode/docs found)")
        return 0
    now = now_ms()
    entries = []
    for path, lock, p in matching_locks(root, opts["prefix"]):
        exp = number_field(lock, "expiresAt") or 0
        state, left = ("expired", 0) if exp <= now else ("active", (exp - now) // 1000)
        if opts["json"]:
            entries.append({"lockPath": path, "prefix": p, "state": state, "expired": state == "expired", "lock": lock})
        else:
            print("%-14s %-8s %-8s %-24s %s" % (p, state, "%ds" % left, text_field(lock, "owner"), text_field(lock, "specPath")))
    if opts["json"]:
        print(to_json({"now": now, "docs": root, "locks": entries}))
    else:
        print("")
        print("docs: %s" % root)
    return 0


def cmd_gc(opts):
    root = find_docs(opts["docs"])
    if root is None:
        print("nothing to collect (no .vscode/docs found)")
        return 0
    now, removed = now_ms(), 0
    for path, lock, _ in list(matching_locks(root, opts["prefix"])):
        if (number_field(lock, "expiresAt") or 0) > now:
            continue
        try:
            os.remove(path)
        except FileNotFoundError:
            continue  # already gone (a concurrent release / gc), like rm -f
        except OSError:
            die("FAIL: cannot remove %s" % path)
        try:
            os.rmdir(os.path.dirname(path))
        except OSError:
            pass
        print("REMOVED: %s" % path)
        removed += 1
    print("collected %d expired lock(s) under %s" % (removed, root))
    return 0


def parse(argv):
    if not argv:
        usage()
    command = argv[0]
    if command in ("-h", "--help", "help"):
        usage()
    if command not in ("acquire", "release", "heartbeat", "status", "gc", "prune"):
        usage("unknown command: %s" % command)
    opts = {"command": command, "spec": "", "prefix": "", "owner": "", "ttl": "", "docs": "", "force": False, "json": False}
    rest = argv[1:]
    i = 0
    while i < len(rest):
        a = rest[i]
        if a in ("--prefix", "--owner", "--ttl", "--docs"):
            if i + 1 >= len(rest):
                usage("missing value for %s" % a)
            opts[a[2:]] = rest[i + 1]
            i += 2
        elif a == "--force":
            opts["force"], i = True, i + 1
        elif a == "--json":
            opts["json"], i = True, i + 1
        elif a in ("-h", "--help"):
            usage()
        elif a.startswith("-"):
            usage("unknown option: %s" % a)
        elif not opts["spec"]:
            opts["spec"], i = a, i + 1
        else:
            usage("unexpected argument: %s" % a)
    if command in ("acquire", "release", "heartbeat") and not opts["spec"]:
        usage()
    return opts


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        opts = parse(argv)
        command = opts["command"]
        if command in ("status",):
            return cmd_status(opts)
        if command in ("gc", "prune"):
            return cmd_gc(opts)
        lk = Lock(opts)
        return {"acquire": cmd_acquire, "release": cmd_release, "heartbeat": cmd_heartbeat}[command](lk, opts)
    except Exit as exc:
        if exc.message:
            print(exc.message, file=sys.stderr if exc.to_stderr else sys.stdout)
        return exc.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
