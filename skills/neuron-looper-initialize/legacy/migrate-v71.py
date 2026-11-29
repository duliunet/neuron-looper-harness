#!/usr/bin/env python3
"""looper v71 S4: migrate <p>-looper-milestone and <p>-brainstorm instances to thin instances.
Usage: migrate-v71.py [--apply] [--skills DIR] [--out DIR] [prefix ...]  (dry-run by default).
Prefixes default to every <p>-looper-milestone under the skills dir. Optional aid; the procedure is references/migrate-v71.md.
Lossless rule: every line not classified generic is written verbatim into the new instance;
generic lines absent from core are listed in common-residue-*.md (this dir)."""
import os, re, sys, json, collections, hashlib
APPLY = '--apply' in sys.argv
def opt(k, d):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SK = opt('--skills', 'skills'); OUT = opt('--out', '.')
_skip = {opt('--skills', None), opt('--out', None)}
P = [a for a in sys.argv[1:] if not a.startswith('--') and a not in _skip] or sorted(
    n[:-len('-looper-milestone')] for n in os.listdir(SK) if n.endswith('-looper-milestone'))
DEL = ['spec-control.md', 'build.md', 'gates.md', 'ship.md', 'discussion.md', 'disciplines.md', 'crew.md']
TH = max(2, (len(P) + 1) // 2)  # 'generic' = present in at least half of the instances
def norm(p, s):
    s = s.strip()
    s = re.sub(r'\b%s-(?!looper-(?!milestone))' % re.escape(p), '<prefix>-', s)
    s = s.replace('runs/%s/' % p, 'runs/<prefix>/').replace('`%s`' % p, '`<prefix>`')
    return s
def rd(f):
    return open(f, encoding='utf-8').read().split('\n') if os.path.isfile(f) else None
def corpus(d):
    out = set()
    for r, _, fs in os.walk(d):
        for f in fs:
            if f.endswith('.md'):
                out |= {l.strip() for l in rd(os.path.join(r, f))}
    return out
CORE = corpus(os.path.join(SK, 'neuron-looper-core')) | corpus(os.path.join(SK, 'neuron-looper-initialize'))
def freq(fname, kind):
    c = collections.Counter()
    for p in P:
        L = rd(os.path.join(SK, kind % p, fname))
        if L: c.update({norm(p, l) for l in L if l.strip()})
    return c
moves = collections.defaultdict(list); residue = collections.defaultdict(set); stats = {}
newfiles = {}
# ---------- milestone ----------
FILES = DEL + ['SKILL.md', 'CHANGELOG.md']
FQ = {f: freq(f, '%s-looper-milestone') for f in FILES}
for p in P:
    d = os.path.join(SK, p + '-looper-milestone')
    notes, hist, rows = [], [], []
    st = collections.Counter()
    for f in FILES:
        L = rd(os.path.join(d, f if f in ('SKILL.md', 'CHANGELOG.md') else 'references/' + f))
        if L is None: continue
        keep = set()
        for i, l in enumerate(L):
            if not l.strip(): continue
            n = norm(p, l)
            if FQ[f][n] >= TH:
                cls = 'generic'
                if l.strip() not in CORE and n not in CORE: residue[f].add(n); cls = 'generic-residue'
            else:
                cls = 'moved'; keep.add(i)
            st[cls] += 1
            moves[p].append((f, i + 1, cls))
        if keep:
            body = '\n'.join(L[i] for i in sorted(keep)) if f == 'CHANGELOG.md' else None
            # nearest heading context
            txt, head, last = [], None, None
            for i, l in enumerate(L):
                if re.match(r'#{1,6} ', l): head = l
                if i in keep:
                    if head and head != last and head != l: txt.append(head); last = head
                    if l == head: last = head
                    txt.append(l)
            (hist if f == 'CHANGELOG.md' else notes).append('## from %s\n\n%s\n' % (f, '\n'.join(txt)))
    # read-table rows from old SKILL that point to kept project files
    old = rd(os.path.join(d, 'SKILL.md'))
    kept = sorted(x for x in os.listdir(os.path.join(d, 'references')) if x not in DEL)
    fm = old[:old.index('---', 1) + 1]
    for l in old:
        if l.startswith('|') and (re.search(r'`(references|scripts)/([\w.-]+)`', l)):
            refs = re.findall(r'`references/([\w.-]+)`', l)
            if any(r in kept for r in refs) or 'scripts/' in l and '`scripts/' in l:
                rows.append(l)
    title = next(l for l in old if l.startswith('# '))
    skill = fm + ['', title, '',
      '用途: `%s` 项目的 looper milestone 薄实例 —— 通用规则全在 `neuron-looper-core`; 本文件只放项目路由与项目文件。' % p,
      '', '| 步骤 | 做什么 |', '|---|---|',
      '| 1 装载 core | ★显式调入★ `neuron-looper-core` (Skill 工具; 无则 Read 本 SKILL.md 目录的同级 `neuron-looper-core/SKILL.md`, 根序 `<ws>/.vscode/skills`→`<ws>/.opencode/skills`→`~/.config/opencode/skills`, 皆无→停报) |',
      '| 2 版本核对 | core 缺失, 或 core 标题 (vNN) < `references/project.md` 的 `core_min` → **立即停下报告**, 不凭本文件或记忆手搓 |',
      '| 3 走 core 车道 | 每次入场 → core spec-control → 管理 / 讨论 / 施工; `<inst>` = 本目录 |',
      '| 4 项目事实 | 下方项目读表; 旧规则的项目专属行 → `references/project-notes.md` (按标题 grep) |',
      '', '致命规则: 同 core ①–⑤ (显式调入 · 闸是产物 · 切片出口 ⑤ · 诊断上限 · 代码是事实); 讨论态 Gate 0 = ★显式调入★ `%s-brainstorm`。' % p,
      '其余: 见下方读表 —— 走到某行, 下一次工具调用就是 `Read` 该文件。', '',
      '## 项目读表', '', '| 时机 | 读 |', '|---|---|'] + rows + [
      '| 骨架版本史 (运行时不读) | `references/history-notes.md` |', '']
    nf = {os.path.join(d, 'SKILL.md'): '\n'.join(skill)}
    nf[os.path.join(d, 'references/project-notes.md')] = '# %s 项目备注 (v71 迁移)\n\n> 由 v71 迁移从旧规则文件原样搬入的项目专属行 (按来源文件分节, 保留最近标题作语境)。通用规则见 `neuron-looper-core`。\n\n' % p + '\n'.join(notes) + '\n'
    nf[os.path.join(d, 'references/history-notes.md')] = '# %s 版本史备注 (v71 迁移, 运行时不读)\n\n' % p + '\n'.join(hist) + '\n'
    pm = open(os.path.join(d, 'references/project.md'), encoding='utf-8').read()
    m = re.search(r'```json looper-project\n(.*?)\n```', pm, re.S)
    cfg = json.loads(m.group(1)); assert 'agent_runtime' in cfg, p
    cfg['core_min'] = 71
    nf[os.path.join(d, 'references/project.md')] = pm[:m.start(1)] + json.dumps(cfg, ensure_ascii=False) + pm[m.end(1):]
    newfiles[p] = (d, nf); stats[p] = st
# ---------- brainstorm ----------
BQ = freq('SKILL.md', '%s-brainstorm')
bstats = {}
for p in P:
    d = os.path.join(SK, p + '-brainstorm'); L = rd(os.path.join(d, 'SKILL.md'))
    fm = L[:L.index('---', 1) + 1]; keep = set(); st = collections.Counter()
    for i, l in enumerate(L[len(fm):], len(fm)):
        if not l.strip(): continue
        n = norm(p, l)
        if BQ[n] >= TH: st['generic'] += 1; residue['brainstorm/SKILL.md'].add(n); moves['bs-' + p].append(('SKILL.md', i + 1, 'generic-residue'))
        else: st['moved'] += 1; keep.add(i); moves['bs-' + p].append(('SKILL.md', i + 1, 'moved'))
    txt, head, last = [], None, None
    for i, l in enumerate(L):
        if re.match(r'#{1,6} ', l): head = l
        if i in keep:
            if head and head != last and head != l: txt.append(head); last = head
            if l == head: last = head
            txt.append(l)
    title = next(l for l in L if l.startswith('# '))
    extra = sorted(os.listdir(os.path.join(d, 'references'))) if os.path.isdir(os.path.join(d, 'references')) else []
    skill = fm + ['', title, '',
      '用途: `%s` 域的「是否要动」决策薄实例 —— 方法 (六问 · 外部可行性 · 三层目标与开工门槛 · 否决票 · 成本模型 · 输出契约) 全在 `neuron-looper-brainstorm`; 本文件只放域口径。' % p,
      '', '| 步骤 | 做什么 |', '|---|---|',
      '| 1 装载方法 | ★显式调入★ `neuron-looper-brainstorm` (Skill 工具; 无则 `Read ../neuron-looper-brainstorm/SKILL.md`); 缺失 → 停下报告 |',
      '| 2 域口径 | `Read references/project-lens.md` (六问域例 · §4 否决对照表 · 域成本行) |',
      '| 3 交付 | 按通用方法 §6 输出契约写进在办 spec; Gate 0 回执须列出本实例 + 通用方法两次加载 |',
      '', '致命规则: 用户点头前不写代码 · 六问任一答不上就停 · 开工门槛未满足不出「开干」 · 否决票须本轮现场证据 · 无回执 = `brainstorm✗`。',
      '其余: 见下方读表 —— 走到某行, 下一次工具调用就是 `Read` 该文件。', '',
      '| 时机 | 读 |', '|---|---|',
      '| 每次 Gate 0 | `references/project-lens.md` |'] + ['| 域案例 / 索引 (按需 grep) | `references/%s` |' % x for x in extra] + ['']
    lens = '# %s brainstorm 域口径 (v71 迁移)\n\n> 由 v71 迁移从旧 SKILL 原样搬入的域专属行 (保留最近标题作语境)。通用方法见 `neuron-looper-brainstorm`。\n\n' % p + '\n'.join(txt) + '\n'
    newfiles['bs-' + p] = (d, {os.path.join(d, 'SKILL.md'): '\n'.join(skill), os.path.join(d, 'references/project-lens.md'): lens})
    bstats[p] = st
# ---------- verification ----------
def verify(key, oldfiles):
    d, nf = newfiles[key]
    pool = set()
    for f, t in nf.items(): pool |= {l.strip() for l in t.split('\n')}
    for r, _, fs in os.walk(d):
        for f in fs:
            pth = os.path.join(r, f)
            if pth not in nf and f.endswith('.md') and os.path.basename(f) not in DEL and not (f == 'CHANGELOG.md'):
                pool |= {l.strip() for l in rd(pth)}
    miss = []
    for (f, ln, cls) in moves[key]:
        if cls != 'moved': continue
        src = os.path.join(d, f if f in ('SKILL.md', 'CHANGELOG.md') else 'references/' + f)
        l = rd(src)[ln - 1].strip()
        if l not in pool: miss.append((f, ln, l))
    return miss
report = ['# v71 migration verification', '', '| instance | generic (in core) | generic-residue | moved verbatim | missing |', '|---|---|---|---|---|']
allmiss = 0
for p in P:
    m = verify(p, None); allmiss += len(m); s = stats[p]
    report.append('| %s-looper-milestone | %d | %d | %d | %d |' % (p, s['generic'], s['generic-residue'], s['moved'], len(m)))
for p in P:
    m = verify('bs-' + p, None); allmiss += len(m); s = bstats[p]
    report.append('| %s-brainstorm | 0 | %d | %d | %d |' % (p, s['generic'], s['moved'], len(m)))
report.append('\nTotal missing: %d' % allmiss)
print('\n'.join(report))
if APPLY:
    assert allmiss == 0
    for k, (d, nf) in newfiles.items():
        for f, t in nf.items():
            os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(t)
        if not k.startswith('bs-'):
            for f in DEL: 
                x = os.path.join(d, 'references', f)
                if os.path.exists(x): os.remove(x)
            os.remove(os.path.join(d, 'CHANGELOG.md'))
    for k, mv in moves.items():
        open(os.path.join(OUT, 'moves-%s.tsv' % k), 'w', encoding='utf-8').write('file\tline\tclass\n' + '\n'.join('%s\t%d\t%s' % x for x in mv) + '\n')
    with open(os.path.join(OUT, 'common-residue.md'), 'w', encoding='utf-8') as o:
        o.write('# Lines common to >= %d instances but not found verbatim in core / initialize (normalized; kept here for review)\n' % TH)
        for f in sorted(residue):
            o.write('\n## %s (%d)\n\n' % (f, len(residue[f])) + '\n'.join(sorted(residue[f])) + '\n')
    open(os.path.join(OUT, 'verification.md'), 'w', encoding='utf-8').write('\n'.join(report) + '\n')
