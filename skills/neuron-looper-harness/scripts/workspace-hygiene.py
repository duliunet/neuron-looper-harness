#!/usr/bin/env python3
"""workspace-hygiene.py — read-only worktree and scratch inventory (Python 3.8+ stdlib).

Prints, per repository, every git worktree with branch / dirty / ledger status, then every
$HOME/tmp directory with size, mtime and whether this session owns it. It changes nothing and
never deletes: removal is the owner's or the user's decision (references/worktree-lifecycle.md).

Usage: workspace-hygiene.py [--workspace DIR] [--session ID] [--depth N] [--redact] [--json]
  --workspace DIR   workspace root (default: cwd); the ledger is DIR/.vscode/docs/worktrees.md
  --session ID      owner id (default: NEURON_LOOPER_SESSION / OPENCODE_SESSION_ID; empty = no owner,
                    the report falls back to the ledger row and the directory mtime)
  --depth N         directory levels to scan for repositories (default 3, 1..6)
  --redact          print paths relative to the home directory (committed evidence)
  --json            machine-readable output

Exit: 0 inventory printed (findings included) · 2 usage error.
"""
import json
import os
import re
import subprocess
import sys
import time

GIT_TIMEOUT = 20
MAX_TMP_ROWS = 40
MAX_SIZE_ENTRIES = 50000


def run_git(args, cwd):
    try:
        proc = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=GIT_TIMEOUT, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.decode("utf-8", "replace") if proc.returncode == 0 else None


def default_session(env=None):
    """Session id: NEURON_LOOPER_SESSION wins; OPENCODE_SESSION_ID is the fallback."""
    env = os.environ if env is None else env
    return env.get("NEURON_LOOPER_SESSION") or env.get("OPENCODE_SESSION_ID") or ""


def redact_path(path, home=None):
    """Replace the home prefix with `~` so committed evidence carries no user path."""
    home = home or os.path.expanduser("~")
    if not path:
        return path
    if path == home:
        return "~"
    return "~" + path[len(home):] if path.startswith(home + os.sep) else path


def normalize(path, base):
    path = os.path.expanduser((path or "").strip().strip("`"))
    if not path:
        return ""
    if not os.path.isabs(path):
        path = os.path.join(base, path)
    return os.path.realpath(path)


def parse_ledger(workspace):
    """{realpath: {branch, purpose, spec, owner, created, cleanup}} from the markdown table."""
    path = os.path.join(workspace, ".vscode", "docs", "worktrees.md")
    rows = {}
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            lines = fh.readlines()
    except OSError:
        return rows, path
    header, cols = None, {}
    for raw in lines:
        line = raw.rstrip("\r\n")
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            low = [c.lower() for c in cells]
            if "path" in low and "branch" in low:
                header = low
                cols = {name: low.index(name) for name in ("path", "branch", "purpose", "spec", "owner", "created", "cleanup") if name in low}
            continue
        if re.fullmatch(r"[-:\s|]+", line.replace("|", " ")):
            continue
        row = {name: (cells[index] if index < len(cells) else "") for name, index in cols.items()}
        key = normalize(row.get("path", ""), workspace)
        if key:
            rows[key] = row
    return rows, path


def stale_ledger_rows(ledger, registered_paths):
    """Open ledger rows with no live worktree; closed rows are history, not findings."""
    return [{"path": p, "branch": (row or {}).get("branch", ""), "cleanup": (row or {}).get("cleanup", "")}
            for p, row in ledger.items()
            if p not in registered_paths and not (row or {}).get("cleanup", "").lower().startswith("closed")]


def find_repos(workspace, ledger, max_depth=3):
    """Workspace root, repos up to max_depth levels down, and each ledger path's repository."""
    # A linked worktree has a .git *file*; only main checkouts get their own row.
    candidates, stack = [workspace], [(workspace, 0)]
    while stack:
        current, depth = stack.pop()
        try:
            with os.scandir(current) as it:
                entries = list(it)
        except OSError:
            continue
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False):
                continue
            if entry.name in (".git", "node_modules", ".vscode"):
                continue
            if os.path.isdir(os.path.join(entry.path, ".git")):
                candidates.append(entry.path)
                continue  # a checkout: its worktrees come from git, do not descend
            if depth + 1 < max_depth:
                stack.append((entry.path, depth + 1))
    if os.path.isdir(os.path.join(workspace, ".vscode", ".git")):
        candidates.append(os.path.join(workspace, ".vscode"))
    for path in list(ledger):
        if os.path.isdir(path):
            top = run_git(["rev-parse", "--show-toplevel"], path)
            if top:
                candidates.append(top.strip())
    seen, repos = set(), []
    for path in candidates:
        real = os.path.realpath(path)
        if real not in seen and os.path.exists(os.path.join(real, ".git")):
            seen.add(real)
            repos.append(real)
    return repos


def worktrees(repo):
    out = run_git(["worktree", "list", "--porcelain"], repo)
    if out is None:
        return []
    found, current = [], None
    for line in out.splitlines():
        if line.startswith("worktree "):
            if current:
                found.append(current)
            current = {"path": line[len("worktree "):].strip(), "branch": "", "prunable": False, "detached": False}
        elif current is not None:
            if line.startswith("branch "):
                current["branch"] = line[len("branch "):].strip().replace("refs/heads/", "")
            elif line.startswith("detached"):
                current["detached"] = True
            elif line.startswith("prunable"):
                current["prunable"] = True
    if current:
        found.append(current)
    # `git worktree list` prints the main checkout first; a ledger path may itself be a
    # linked worktree, so repo identity must come from the list, not from the cwd.
    root = os.path.realpath(found[0]["path"]) if found else os.path.realpath(repo)
    for index, wt in enumerate(found):
        wt["main"] = index == 0
        wt["repo_root"] = root
    return found


def is_dirty(path):
    if not os.path.isdir(path):
        return None
    out = run_git(["status", "--porcelain"], path)
    return None if out is None else bool(out.strip())


def dir_size(path):
    total, count = 0, 0
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
                count += 1
            except OSError:
                continue
            if count >= MAX_SIZE_ENTRIES:
                return total, count, True
    return total, count, False


def human_size(n):
    for unit in ("B", "KiB", "MiB", "GiB"):
        if n < 1024 or unit == "GiB":
            return "%.1f %s" % (n, unit) if unit != "B" else "%d B" % n
        n /= 1024.0
    return "%.1f GiB" % n


def owns_dir(entry, session):
    """True when the purpose directory carries this session's id, directly or as a child."""
    marker = (session or "")[:8]
    if not marker:
        return False
    # Boundary match, not a substring: session `test` must not own `test-case-upload`.
    if entry.name == marker or entry.name.startswith(marker + "-") or entry.name.startswith(marker + "_") \
            or entry.name.endswith("-" + marker):
        return True
    try:
        with os.scandir(entry.path) as it:
            return any(e.is_dir(follow_symlinks=False) and e.name == marker for e in it)
    except OSError:
        return False


def ledger_owner(path, ledger):
    """Ledger row that is or contains this directory; the fallback when no session id is known."""
    real = os.path.realpath(path)
    for wt, row in ledger.items():
        if wt == real or wt.startswith(real + os.sep):
            return row.get("owner", "") or "ledger"
    return ""


def temp_dirs(session, ledger):
    home = os.path.expanduser("~")
    base = os.path.join(home, "tmp")
    rows = []
    try:
        with os.scandir(base) as it:
            for entry in it:
                if not entry.is_dir(follow_symlinks=False):
                    continue
                try:
                    stat = entry.stat()
                except OSError:
                    continue
                size, count, capped = dir_size(entry.path)
                mine = owns_dir(entry, session)
                rows.append({
                    "path": entry.path,
                    "size": size,
                    "size_label": human_size(size) + ("+" if capped else ""),
                    "files": count,
                    "mtime": int(stat.st_mtime),
                    "age_days": max(0.0, (time.time() - stat.st_mtime) / 86400.0),
                    "mine": mine,
                    "owner": "this-session" if mine else (ledger_owner(entry.path, ledger) or "unknown"),
                })
    except OSError:
        return base, []
    # Oldest first: the directories most worth reviewing lead; this session's own dirs first.
    rows.sort(key=lambda r: (not r["mine"], -r["age_days"], -r["size"]))
    return base, rows


def main(argv):
    workspace = os.getcwd()
    scan_depth = 3
    no_spec_note = False
    session = default_session()
    as_json = False
    redact = False
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("--workspace", "--session", "--depth"):
            if i + 1 >= len(argv) or (arg != "--session" and not argv[i + 1]):
                print("missing value for %s" % arg, file=sys.stderr)
                return 2
            if arg == "--workspace":
                workspace = os.path.abspath(argv[i + 1])
            elif arg == "--depth":
                try:
                    scan_depth = int(argv[i + 1])
                except ValueError:
                    print("--depth needs an integer 1..6", file=sys.stderr)
                    return 2
                if not 1 <= scan_depth <= 6:
                    print("--depth needs 1..6", file=sys.stderr)
                    return 2
            else:
                session = argv[i + 1]
            i += 2
            continue
        if arg == "--json":
            as_json = True
            i += 1
            continue
        if arg == "--redact":
            redact = True
            i += 1
            continue
        if arg in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        print("unknown option: %s" % arg, file=sys.stderr)
        return 2
    if not os.path.isdir(workspace):
        print("workspace not found: %s" % workspace, file=sys.stderr)
        return 2

    ledger, ledger_path = parse_ledger(workspace)
    repos = find_repos(workspace, ledger, scan_depth)
    by_path, registered_paths = {}, set()
    for repo in repos:
        for wt in worktrees(repo):
            path = os.path.realpath(wt["path"])
            if path in by_path:
                continue
            row = ledger.get(path)
            if row:
                registered_paths.add(path)
            main = wt.get("main", False)
            state = "main" if main else ("registered" if row else "unregistered")
            if not main and (wt["prunable"] or not os.path.isdir(path)):
                state = "stale"
            by_path[path] = {
                "repo": wt.get("repo_root", repo),
                "path": path,
                "branch": wt["branch"] or ("detached" if wt["detached"] else ""),
                "dirty": is_dirty(path),
                "state": state,
                "cleanup": (row or {}).get("cleanup", ""),
                "owner": (row or {}).get("owner", ""),
                "main": main,
            }
    worktree_rows = list(by_path.values())
    worktree_rows.sort(key=lambda r: (r["main"], r["state"] != "unregistered", r["path"]))
    stale_rows = stale_ledger_rows(ledger, registered_paths)
    closed_rows = [p for p, row in ledger.items()
                   if (row or {}).get("cleanup", "").lower().startswith("closed")]
    tmp_base, tmp_rows = temp_dirs(session, ledger)

    def show(path):
        return redact_path(path) if redact else path

    if as_json:
        worktrees_out = [{**row, "repo": show(row["repo"]), "path": show(row["path"])} for row in worktree_rows]
        tmp_out = [{**row, "path": show(row["path"])} for row in tmp_rows]
        print(json.dumps({"workspace": show(workspace), "session": session, "ledger": show(ledger_path),
                          "worktrees": worktrees_out, "ledger_stale": [{**row, "path": show(row["path"])} for row in stale_rows],
                          "ledger_closed": len(closed_rows), "tmp_base": show(tmp_base),
                          "tmp_total": len(tmp_rows), "tmp": tmp_out}, ensure_ascii=False, indent=2))
        return 0

    print("workspace-hygiene: %s (session %s)" % (show(workspace), session))
    if ledger:
        ledger_note = "%d rows (%d closed)" % (len(ledger), len(closed_rows))
    elif os.path.isfile(ledger_path):
        ledger_note = "exists, no rows"
    else:
        ledger_note = "absent — create it before the next worktree"
    print("ledger: %s (%s)" % (show(ledger_path), ledger_note))
    if not worktree_rows:
        print("worktrees: none found")
    else:
        print("")
        print("| repo | worktree | branch | dirty | state | cleanup |")
        print("|---|---|---|---|---|---|")
        for row in worktree_rows:
            print("| %s | %s%s | %s | %s | %s | %s |" % (
                os.path.basename(row["repo"]), show(row["path"]), " (main)" if row["main"] else "",
                row["branch"] or "-", {True: "yes", False: "no", None: "missing"}[row["dirty"]],
                row["state"], row["cleanup"] or "-"))
    if stale_rows:
        print("")
        print("ledger rows with no live worktree:")
        for row in stale_rows:
            print("  %s (branch %s, cleanup %s)" % (show(row["path"]), row["branch"] or "-", row["cleanup"] or "open"))

    print("")
    print("scratch: %s (%d dirs%s)" % (show(tmp_base), len(tmp_rows),
                                       ", showing %d" % MAX_TMP_ROWS if len(tmp_rows) > MAX_TMP_ROWS else ""))
    if not tmp_rows:
        print("  (no directories)")
    else:
        for row in tmp_rows[:MAX_TMP_ROWS]:
            print("  %-52s %10s  %5d files  %s%s" % (
                show(row["path"]), row["size_label"], row["files"],
                row["owner"] + " ",
                ("older-than-7d" if row["age_days"] > 7 else "%.1fd" % row["age_days"])))
    print("")
    print("report only — nothing was removed. Candidates, dirty/unmerged and unregistered items go into the exit report and a ⏳ row.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
