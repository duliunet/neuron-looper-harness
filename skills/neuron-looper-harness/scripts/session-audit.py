#!/usr/bin/env python3
"""session-audit: read-only runtime audit of heavy-source reads in OpenCode sessions (stdlib only).

Copies the OpenCode sqlite db (+wal/shm) to a temp dir, then reports, for sessions that loaded a
skill matching --skill-pattern: heavy-source whole reads per stage, chars (~tokens = chars/3),
same-session repeat reads / Skill() reloads, and gate command re-runs. Optional --cutoff
splits rows before/after a moment (e.g. a rule's commit time) and groups root sessions by start
time: before (ended before the cutoff) · straddle (started before, active after) · after (started
after), each with its own rework and a per-session table. Gate runs = direct calls of gate.sh /
close-spec.sh / gate-lint.sh / spec-audit.sh (or their .py); failed = exit code != 0 or tool error.

Usage: session-audit.py [--db PATH] [--days N] [--cutoff 2026-01-01T12:00+08:00]
                        [--skill-pattern REGEX] [--json]
Default db: $OPENCODE_DB or ~/.local/share/opencode/opencode.db. No db / not OpenCode → SKIP, exit 0.
Exit 0 report or SKIP · 2 usage. Heuristic: stage = last stage word in the text before the call.
"""
import argparse, collections, contextlib, datetime as dt, json, os, re, shutil, sqlite3, sys, tempfile, time
from urllib.request import pathname2url

HEAVY = [('courts', r'-looper-harness/references/courts\.md'), ('case-law', r'case-law\.md'),
         ('initialize', r'-looper-initialize/'), ('milestone-skill', r'-looper-milestone/SKILL\.md'),
         ('bg-memory', r'-looper-bg-memory/'), ('error-checklist', r'error-checklist\.md'),
         ('milestone-ref', r'-looper-milestone/references/'), ('harness-ref', r'-looper-harness/references/'),
         ('spec', r'docs/[^ ]*spec-[^ ]*\.md')]
STAGES = [('court', r'\bcourt\b|法庭'), ('gate2', r'Gate ?2|gate2'), ('gate1', r'Gate ?1|gate1'),
          ('close', r'\bclose\b|收尾'), ('fast', r'fast lane|快车道|§2[ab]'),
          ('stage0/1', r'Stage ?[01]|goal.card|grounding')]
# A gate run is a direct call: the script name at a command position (start, after ; & | ( or a
# newline, optionally after bash / sh / python3 and a path). A name inside a heredoc string is not.
GATE_CMD = re.compile(r'(?:^|[;&|(]|\n)\s*(?:(?:bash|sh|python3?)\s+)?(?:[^\s;&|()]*/)?'
                      r'(?:gate|close-spec|gate-lint|gate_lint|spec-audit|spec_audit)\.(?:sh|py)(?=\s|$|[;&|)])')
SHELL_READ = re.compile(r'\b(cat|sed|head|tail|less|grep|rg|awk)\b')
FILE_TOKEN = r'[\w./~-]*(?:%s)[\w./-]*'


def copy_db(src):
    tmp = tempfile.mkdtemp(prefix='session-audit.')
    dst = os.path.join(tmp, 'opencode.db')
    try:  # one consistent snapshot even while OpenCode writes (WAL included)
        with contextlib.closing(sqlite3.connect(f'file:{pathname2url(os.path.abspath(src))}?mode=ro', uri=True, timeout=5)) as s, \
                contextlib.closing(sqlite3.connect(dst)) as d:
            s.backup(d)
        return tmp
    except sqlite3.Error:
        shutil.rmtree(tmp, ignore_errors=True)
        tmp = tempfile.mkdtemp(prefix='session-audit.')
    for ext in ('', '-wal', '-shm'):
        if os.path.exists(src + ext):
            shutil.copy2(src + ext, os.path.join(tmp, 'opencode.db' + ext))
    return tmp


def tool_failed(state):
    """Exit code != 0, or the tool itself errored. Output text is never consulted."""
    if state.get('status') == 'error':
        return True
    meta = state.get('metadata') if isinstance(state.get('metadata'), dict) else {}
    code = meta.get('exit', meta.get('exitCode'))
    return isinstance(code, int) and code != 0


def tool_text(state):
    content = state.get('content')
    if isinstance(content, list):
        return ''.join(x.get('text', '') for x in content if isinstance(x, dict) and x.get('type') == 'text')
    return str(state.get('output', ''))


def audit(db, since_ms, cutoff_ms, skill_re):
    parent = dict(db.execute('select id, parent_id from session_v2'))
    warned = set()
    def root(s):
        seen = set()
        while parent.get(s):
            if s in seen:  # a parent_id loop: stop here instead of spinning forever (warn once per node)
                if s not in warned:
                    warned.add(s)
                    print(f'WARN session-audit: parent_id loop at {s}', file=sys.stderr)
                break
            seen.add(s)
            s = parent[s]
        return s
    compactions = collections.Counter(s for (s,) in db.execute(
        "select session_id from session_message where type='compaction'"))
    stage = collections.defaultdict(lambda: 'pre-stage')
    rows, invoked, skill_loads, gate_runs = [], set(), collections.Counter(), collections.defaultdict(list)
    heavy_any = re.compile(FILE_TOKEN % '|'.join(p for _, p in HEAVY))
    q = ("select session_id, time_created, data from session_message where type='assistant' "
         "and time_created > ? order by session_id, seq")
    for sid, t, data in db.execute(q, (since_ms,)):
        try:
            msg = json.loads(data)
        except ValueError:
            continue
        r = root(sid)
        for part in msg.get('content') or []:
            if not isinstance(part, dict):
                continue
            if part.get('type') in ('text', 'reasoning'):
                text, last, pos = part.get('text', '')[-3000:], None, -1
                for name, pat in STAGES:
                    for m in re.finditer(pat, text):
                        if m.start() > pos:
                            pos, last = m.start(), name
                if last:
                    stage[r] = last
                continue
            if part.get('type') != 'tool':
                continue
            st = part.get('state') or {}
            inp, name, out = st.get('input') or {}, part.get('name'), tool_text(st)
            if name == 'skill':
                sk = str(inp.get('id') or inp.get('name') or '')
                if skill_re.search(sk):
                    invoked.add(r)
                if '-looper-' in sk:
                    skill_loads[(sid, sk)] += 1
                target, whole = 'skill:' + sk, True
            elif name == 'read':
                target = str(inp.get('path') or inp.get('filePath') or '')
                whole = not (inp.get('offset') or inp.get('limit'))
            elif name in ('shell', 'bash'):
                cmd = str(inp.get('command', ''))
                if GATE_CMD.search(cmd):
                    gate_runs[r].append((re.sub(r'\s+', ' ', cmd)[:160], tool_failed(st)))
                if not SHELL_READ.search(cmd):
                    continue
                target = cmd
                whole = bool(re.search(r'\bcat\b', cmd)) and not re.search(r'\|\s*(head|grep|sed|tail)', cmd)
            elif name == 'grep':
                target, whole = str(inp.get('path', '')) + ' grep', False
            else:
                continue
            if re.search(r'-looper-[\w-]+/SKILL\.md', target) and skill_re.search(target):
                invoked.add(r)
            cls = next((k for k, p in HEAVY if re.search(p, target)), None)
            if cls is None and not target.startswith('skill:'):
                continue
            m = heavy_any.search(target)
            rows.append(dict(root=r, sid=sid, after=bool(cutoff_ms and t >= cutoff_ms), tool=name,
                             cls=cls or target, file=(m.group(0) if m else target)[-120:],
                             whole=whole, chars=len(out), stage=stage[r]))
    rows = [x for x in rows if x['root'] in invoked]
    loads = {(root(k[0]),) + k: v for k, v in skill_loads.items() if root(k[0]) in invoked}
    span = {}
    for sid, first, last in db.execute('select session_id, min(time_created), max(time_created) '
                                       'from session_message group by session_id'):
        r = root(sid)
        if r in invoked:
            a, b = span.get(r, (first, last))
            span[r] = (min(a, first), max(b, last))
    return rows, invoked, loads, compactions, {k: v for k, v in gate_runs.items() if k in invoked}, span


PER_SESSION = [('heavy_whole', 'heavy-source whole reads'), ('heavy_chars', 'heavy-source chars'),
               ('skill_loads', 'Skill loads'), ('reloads', 'same-session Skill reloads'),
               ('reloads_no_compaction', '  of which without compaction'),
               ('entry_pack_whole', 'entry-pack.md whole reads'), ('whole_chars', 'all whole-read chars'),
               ('repeat_whole_extra', 'repeat whole reads (extra)'), ('gate_runs', 'gate runs'),
               ('gate_failed', 'gate runs failed'), ('gate_reruns', 'gate same-command reruns')]


def group_of(span, cutoff_ms):
    first, last = span
    return 'after' if first >= cutoff_ms else 'straddle' if last >= cutoff_ms else 'before'


def rework(rows, loads, compactions, gates):
    rep = collections.Counter((x['root'], x['file']) for x in rows if x['whole'] and x['tool'] != 'grep')
    reloads = {k: v - 1 for k, v in loads.items() if v > 1}
    runs = [c for v in gates.values() for c in v]
    reruns = sum(n - 1 for v in gates.values() for n in collections.Counter(c[0] for c in v).values() if n > 1)
    return dict(repeat_whole_pairs=sum(1 for v in rep.values() if v > 1),
                repeat_whole_extra=sum(v - 1 for v in rep.values() if v > 1),
                skill_loads=sum(loads.values()), same_session_skill_reloads=sum(reloads.values()),
                reloads_without_compaction=sum(v for (_, s, _), v in reloads.items() if not compactions[s]),
                reloads_by_skill=dict(collections.Counter(
                    k[2] for k, v in reloads.items() for _ in range(v)).most_common(8)),
                gate_runs=len(runs), gate_runs_failed=sum(1 for c in runs if c[1]),
                gate_same_cmd_reruns=reruns)


def group_metrics(rows, loads, compactions, gates, roots):
    R = [x for x in rows if x['root'] in roots]
    rw = rework(R, {k: v for k, v in loads.items() if k[0] in roots}, compactions,
                {k: v for k, v in gates.items() if k in roots})
    heavy = [x for x in R if x['whole'] and not x['cls'].startswith('skill:') and x['cls'] != 'spec']
    top = collections.Counter()
    for x in R:
        if x['whole']:
            top[x['cls']] += x['chars']
    tot = dict(heavy_whole=len(heavy), heavy_chars=sum(x['chars'] for x in heavy),
               skill_loads=rw['skill_loads'], reloads=rw['same_session_skill_reloads'],
               reloads_no_compaction=rw['reloads_without_compaction'],
               entry_pack_whole=sum(1 for x in R if x['whole'] and 'entry-pack' in x['file']),
               whole_chars=sum(x['chars'] for x in R if x['whole']),
               repeat_whole_extra=rw['repeat_whole_extra'], gate_runs=rw['gate_runs'],
               gate_failed=rw['gate_runs_failed'], gate_reruns=rw['gate_same_cmd_reruns'])
    n = len(roots)
    return dict(sessions=n, totals=tot, per_session={k: round(v / n, 2) if n else None for k, v in tot.items()},
                rework=rw, top=top.most_common(6))


def summarize(rows, invoked, loads, compactions, gates, span, cutoff_ms):
    def block(sub):
        by = collections.defaultdict(lambda: [0, 0, 0])
        for x in sub:
            b = by[x['cls']]; b[0] += 1; b[1] += x['whole']; b[2] += x['chars'] if x['whole'] else 0
        return {k: dict(calls=v[0], whole=v[1], whole_chars=v[2], approx_tokens=v[2] // 3)
                for k, v in sorted(by.items(), key=lambda kv: -kv[1][2])}
    per_stage = collections.defaultdict(lambda: [0, 0])
    for x in rows:
        if x['whole'] and not x['cls'].startswith('skill:') and x['cls'] not in ('spec', 'milestone-ref', 'harness-ref'):
            per_stage[x['stage']][0] += 1; per_stage[x['stage']][1] += x['chars']
    out = dict(sessions=len(invoked), rows=len(rows),
               before=block([x for x in rows if not x['after']]),
               heavy_whole_by_stage={k: dict(whole=v[0], chars=v[1]) for k, v in per_stage.items()},
               rework=rework(rows, loads, compactions, gates))
    if cutoff_ms:
        out['after'] = block([x for x in rows if x['after']])
        out['sessions_after'] = len({x['root'] for x in rows if x['after']})
        groups = collections.defaultdict(set)
        for r in invoked:
            if r in span:
                groups[group_of(span[r], cutoff_ms)].add(r)
        out['groups'] = {g: group_metrics(rows, loads, compactions, gates, groups.get(g, set()))
                         for g in ('before', 'straddle', 'after')}
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--db', default=os.environ.get('OPENCODE_DB') or os.path.expanduser('~/.local/share/opencode/opencode.db'))
    ap.add_argument('--days', type=float, default=7)
    ap.add_argument('--cutoff', default='')
    ap.add_argument('--skill-pattern', default=r'-looper-(harness|milestone)\b')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    if not os.path.isfile(a.db):
        print(f'SKIP session-audit: no OpenCode db at {a.db}')
        return 0
    try:
        cutoff_ms = int(dt.datetime.fromisoformat(a.cutoff).timestamp() * 1000) if a.cutoff else 0
    except ValueError:
        print('usage: --cutoff must be ISO 8601, e.g. 2026-01-01T12:00+08:00', file=sys.stderr)
        return 2
    tmp = copy_db(a.db)
    try:
        db = sqlite3.connect(f'file:{os.path.join(tmp, "opencode.db")}?mode=ro', uri=True)
        try:
            res = summarize(*audit(db, int((time.time() - a.days * 86400) * 1000), cutoff_ms,
                                   re.compile(a.skill_pattern)), cutoff_ms)
        except sqlite3.Error as exc:
            print(f'SKIP session-audit: db not readable as OpenCode schema ({exc})')
            return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    print(f"sessions {res['sessions']} · tool rows {res['rows']}")
    for part in ('before', 'after'):
        if part in res:
            print(f'\n== {part} (class · calls · whole · whole chars · ~tok)')
            for k, v in list(res[part].items())[:15]:
                print(f"{k:40} {v['calls']:5} {v['whole']:5} {v['whole_chars']:9} {v['approx_tokens']:8}")
    print('\n== heavy whole reads by stage:', json.dumps(res['heavy_whole_by_stage'], ensure_ascii=False))
    print('== rework:', json.dumps(res['rework'], ensure_ascii=False))
    if 'groups' in res:
        g = res['groups']
        n = {k: g[k]['sessions'] for k in g}
        print(f"\n== per session by start time (before n={n['before']} · straddle n={n['straddle']} · after n={n['after']})")
        if n['after'] < 5:
            print(f"   sample small: {n['after']} session(s) started after the cutoff (< 5); direction only")
        print(f"{'metric':32} {'before':>10} {'straddle':>10} {'after':>10}")
        fmt = lambda v: '-' if v is None else f'{v:.2f}'
        for key, label in PER_SESSION:
            print(f"{label:32} " + ' '.join(f"{fmt(g[k]['per_session'][key]):>10}" for k in ('before', 'straddle', 'after')))
        for k in ('before', 'straddle', 'after'):
            if g[k]['top']:
                print(f"top {k}: " + ', '.join(f'{c} {v}' for c, v in g[k]['top'][:4]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
