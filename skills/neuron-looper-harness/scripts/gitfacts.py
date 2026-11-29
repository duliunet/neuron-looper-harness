#!/usr/bin/env python3
"""gitfacts — read-only Git facts for the looper harness (Python 3 stdlib only).

Usage: gitfacts.py <subcommand> [args]
  repos [root]                 git repos at depth<=3 under root (SPEC_AUDIT_REPOS overrides), one relative path per line
  state <repo> [--remote] [--uall]  TSV: branch head dirty unpushed upstream [remote]
                               --remote = `git ls-remote --heads origin` (~10s timeout) -> reachable|unreachable
                               --uall = count every untracked file (status -uall)
  fingerprint <repo>           JSON code fingerprint (same algorithm as spec-audit.sh evidence records)
  since <time> [repo] [--all] [--list] [-- pathspec...]
                               commit count since <time> (git log --since); --list prints the commits
  delivered <symbol> [repo]    commits whose diff adds/removes <symbol> (git log -S --oneline)
  added-lines <base> [repo]    file<TAB>added line, for every '+' line of `git diff -U0 <base>`
  volume <base> [repo] [-- pathspec...]  commits=N files=N insertions=N deletions=N since <base>

Never writes: no add / commit / restore / stash / checkout.
Platform-optional: not a repo, no git, no upstream or any read failure -> prints
`SKIP <subcommand>: <reason>` and exits 0 (fingerprint failures raise when imported).
"""
import hashlib, json, os, subprocess, sys

DOC_SUFFIXES = ('.md', '.txt', '.rst', '.log', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.pdf')
DOC_DIRS = ('docs', 'runs')
PRUNE = {'node_modules', 'vendor', '.venv', '.cache', '__pycache__', 'dist', 'out', 'target'}


class Skip(Exception):
    pass


def run(repo, *args, timeout=None, env=None):
    return subprocess.check_output(['git', '-C', repo, *args], stderr=subprocess.DEVNULL,
                                   timeout=timeout, env=env)


# ---- fingerprint: moved verbatim from spec-audit.sh (schema 2); do not change ----
def digest(value):
    return hashlib.sha256(value).hexdigest()


def is_doc(path):
    # Specs, notes and run artifacts change after a test run; keeping them in the
    # code fingerprint would make every honest Gate record look stale.
    clean = path.replace('\\', '/').strip('/')
    if not clean:
        return False
    parts = clean.split('/')
    if any(part in DOC_DIRS for part in parts[:-1]):
        return True
    return clean.lower().endswith(DOC_SUFFIXES)


def code_paths(repo, *args):
    raw = run(repo, 'diff', '--name-only', '-z', *args)
    return [item.decode('utf-8', 'replace') for item in raw.split(b'\0')
            if item and not is_doc(item.decode('utf-8', 'replace'))]


def code_diff(repo, *args):
    paths = code_paths(repo, *args)
    if not paths:
        return b''
    return run(repo, 'diff', '--binary', *args[:args.index('--')], '--', *paths)


def fingerprint(repo):
    head = run(repo, 'rev-parse', 'HEAD').decode().strip()
    worktree = code_diff(repo, 'HEAD', '--')
    staged = code_diff(repo, '--cached', 'HEAD', '--')
    status = run(repo, 'status', '--porcelain=v1', '-z', '--untracked-files=all')
    entries = [x for x in status.split(b'\0') if x.startswith(b'?? ')]
    return {'head': head,
            'code_diff_sha256': digest(worktree),
            'staged_code_diff_sha256': digest(staged),
            'untracked_paths_sha256': digest(b'\0'.join(sorted(entries))),
            'untracked_count': len(entries)}


def code_between(repo, before_head, after_head):
    raw = run(repo, 'diff', '--name-only', '-z', before_head, after_head, '--')
    paths = [item.decode('utf-8', 'replace') for item in raw.split(b'\0')
             if item and not is_doc(item.decode('utf-8', 'replace'))]
    if not paths:
        return b''
    return run(repo, 'diff', '--binary', before_head, after_head, '--', *paths)
# ---- end verbatim block ----


def text(repo, *args, **kw):
    return run(repo, *args, **kw).decode('utf-8', 'replace').strip()


def need_repo(repo):
    try:
        text(repo, 'rev-parse', '--git-dir')
    except FileNotFoundError:
        raise Skip('git not installed')
    except (subprocess.CalledProcessError, OSError):
        raise Skip(f'not a git repository: {repo}')


def default_root():
    try:
        return os.path.dirname(text('.', 'rev-parse', '--show-toplevel'))
    except (subprocess.CalledProcessError, OSError):
        return os.getcwd()


def repos(root=None):
    env = os.environ.get('SPEC_AUDIT_REPOS', '').split()
    if env:
        return env
    root = os.path.realpath(root or default_root())
    if not os.path.isdir(root):
        raise Skip(f'scan root not found: {root}')
    found = []
    for cur, dirs, files in os.walk(root):
        depth = 0 if cur == root else os.path.relpath(cur, root).count(os.sep) + 1
        if '.git' in dirs or '.git' in files:
            rel = os.path.relpath(cur, root)
            found.append(rel.replace(os.sep, '/'))
        dirs[:] = [d for d in dirs if d != '.git' and d not in PRUNE] if depth < 3 else []
    # same order as `find ... -name .git | LC_ALL=C sort` (sort on the .git path)
    return sorted(found, key=lambda s: ('' if s == '.' else s + '/').encode() + b'.git')


def state(repo, remote=False, uall=False):
    need_repo(repo)
    try:
        branch = text(repo, 'rev-parse', '--abbrev-ref', 'HEAD')
    except subprocess.CalledProcessError:
        branch = '?'
    if branch == 'HEAD':
        branch = '(detached)'
    try:
        head = text(repo, 'rev-parse', '--short=7', 'HEAD')
    except subprocess.CalledProcessError:
        head = '-'
    try:
        env = dict(os.environ, GIT_OPTIONAL_LOCKS='0')
        out = run(repo, 'status', '--porcelain', *(['-uall'] if uall else []), env=env).decode('utf-8', 'replace')
        dirty = str(len(out.splitlines()))
    except subprocess.CalledProcessError:
        dirty = '?'
    try:
        upstream = text(repo, 'rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}')
        try:
            unpushed = text(repo, 'rev-list', '--count', '@{u}..HEAD')
        except subprocess.CalledProcessError:
            unpushed = '?'
    except subprocess.CalledProcessError:
        upstream, unpushed = '-', '-'
    row = {'branch': branch, 'head': head, 'dirty': dirty, 'unpushed': unpushed, 'upstream': upstream}
    if remote:
        try:
            run(repo, 'ls-remote', '--heads', 'origin', timeout=10)
            row['remote'] = 'reachable'
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
            row['remote'] = 'unreachable'
    return row


def since(when, repo='.', all_refs=False, pathspec=()):
    need_repo(repo)
    out = text(repo, 'log', *(['--all'] if all_refs else []), f'--since={when}', '--oneline',
               *(['--', *pathspec] if pathspec else []))
    return out.splitlines() if out else []


def delivered(symbol, repo='.'):
    need_repo(repo)
    return text(repo, 'log', '-S', symbol, '--oneline')


def added_lines(base, repo='.'):
    need_repo(repo)
    out, cur, header = [], '', False
    for line in run(repo, '-c', 'core.quotepath=false', 'diff', '-U0', base).decode('utf-8', 'replace').splitlines():
        if line.startswith('diff --git '):
            header = True  # file header until the first hunk; an added "++ x" line reads "+++ x"
        elif line.startswith('@@'):
            header = False
        elif header and line.startswith('+++ '):
            cur = line[4:][2:] if line[4:].startswith('b/') else line[4:]
        elif not header and line.startswith('+'):
            out.append(f'{cur}\t{line}')
    return out


def volume(base, repo='.', pathspec=()):
    need_repo(repo)
    commits = len(text(repo, 'log', '--oneline', f'{base}..HEAD').splitlines())
    ins = dels = files = 0
    for line in text(repo, 'diff', '--numstat', base, 'HEAD', '--', *pathspec).splitlines():
        a, d, _ = line.split('\t', 2)
        files += 1
        ins += int(a) if a.isdigit() else 0
        dels += int(d) if d.isdigit() else 0
    return f'commits={commits}\tfiles={files}\tinsertions={ins}\tdeletions={dels}'


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if argv else 2
    sub, args = argv[0], argv[1:]
    try:
        if sub == 'repos':
            for r in repos(args[0] if args else None):
                print(r)
        elif sub == 'state' and args:
            row = state(args[0], '--remote' in args[1:], '--uall' in args[1:])
            print('\t'.join(row.values()))
        elif sub == 'fingerprint' and args:
            need_repo(args[0])
            for r in args:
                print(json.dumps(fingerprint(os.path.realpath(r)), sort_keys=True))
        elif sub == 'since' and args:
            spec = args[args.index('--') + 1:] if '--' in args else []
            pos = [a for a in (args[:args.index('--')] if '--' in args else args) if not a.startswith('--')]
            commits = since(pos[0], pos[1] if len(pos) > 1 else '.', '--all' in args, spec)
            if '--list' in args:
                for line in commits:
                    print(line)
            else:
                print(len(commits))
        elif sub == 'delivered' and args:
            out = delivered(*args[:2])
            if out:
                print(out)
        elif sub == 'added-lines' and args:
            for line in added_lines(*args[:2]):
                print(line)
        elif sub == 'volume' and args:
            spec = args[args.index('--') + 1:] if '--' in args else []
            pos = args[:args.index('--')] if '--' in args else args
            print(volume(pos[0], pos[1] if len(pos) > 1 else '.', spec))
        else:
            print(f'usage: gitfacts.py {sub} ... (see --help)', file=sys.stderr)
            return 2
    except Skip as why:
        print(f'SKIP {sub}: {why}')
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ValueError) as why:
        print(f'SKIP {sub}: git read failed ({type(why).__name__})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
