# Recall mode — the three-section panorama

> neuron-looper-bg-memory reference. **Read when**: recall mode (the main path), including when harness Stage 1 invokes this skill

## Recall mode: produce the three-section panorama

### Step 0: Pin down the module — don't guess

First confirm **which module** the user wants to recall, and **which kind** it is:

| Kind | Owns | Skeleton lanes |
|---|---|---|
| Backend | Go files (a service dir, a set of `SD*.go`, a plugin) | B1 |
| Frontend | pages / components / hooks / api client files | B2 |
| Full-stack | a set of RPCs **and** the page(s) that consume them | B1 + B2 + the cross-stack contract table |

**The module taxonomy is not hard-coded here.** Read it live, in this order:
1. `ls <repo>/docs/architecture/*.md` — every existing note is a module; its filename is
   the canonical `<module>` name that the looper tiers share (`<prefix>-frame-<module>`,
   `<prefix>-frame-test-<module>`, `references/<module>.md`). Reuse it, never coin a
   synonym.
2. The project's `<prefix>-frame` skill module list, when a note does not exist yet.
3. The repo layout as a last resort (e.g. data-source / gateway / console / ledger /
   training directories in a business repo; `internal/*` services +
   `frontend/src/pages/*.tsx` in a framework repo). A
   directory is a hint, not a boundary — one directory routinely spans several modules.

If the user didn't name one, ask the single question "which module should I
recall?". If they did name one (e.g. a module name, "the training part", "the
Terminal page"), classify its kind out loud and go straight to step 1. **Never draw the diagram from impressions** — your memory of
the module is just as stale as theirs; you must read it live.

### Step 1: Three-lane parallel collection (fire them all in one turn)

These three lanes have no dependencies on each other, so they must go out in
parallel in the same turn — do not run them serially:

**Lane A — progress**: the authoritative source for "how far did it get" is the
in-flight spec under the repo's spec directory (OpenSpec is retired — do not look
for `openspec/`):
```bash
ls -t <workspace>/.vscode/docs/<prefix>/spec-*.md   # one subdir per prefix; in-flight = header 讨论中/暂停/施工中
# read: 📖 阅读导航 → 【当前可开工项】 (what is next) · 🏗 奠基记录 (what was grounded) · 💸 台账 (what inaction costs)
```
An archived spec is history, not progress; real progress lives in the in-flight
spec's dated calibration + grounding records. History still matters for "why": closed and
archived specs carry a `▶ 结论记录` block (goal · result · key decisions · leftovers) — find the
ones on this module with the head-row recall scan in
`neuron-looper-harness/references/work-kinds.md` §3 and fold their key decisions into the panorama.

**Lane B — code skeleton (scan the file structure)**: the source for "what it is
now". Run B1 for backend / full-stack, B2 for frontend / full-stack.

*B1 — Go skeleton*
```bash
cd <repo>/<module-dir>
ls -la                              # which *.go files exist; mtime hints at recent changes
grep -n "^type \|^func " <each-file>.go     # skeleton only, never the whole file
```
`process.go` is often an empty shell of section comments — the real logic is in
`process_*.go` / `instance.go`. The `type` (data structures) and `func` (flow nodes)
lines are enough to reconstruct the flow.

*B2 — TS/React skeleton*
```bash
cd <repo>/<frontend>/src
ls pages components api             # which pages/components/api clients exist
grep -n "^export \(default \)\?\(function\|const\|class\)" pages/<Page>*.tsx components/<X>*.tsx api/*.ts
grep -n "rpc(\|fetch(\|new WebSocket(\|useEffect(\|setInterval(" pages/<Page>*.tsx   # RPC / WS / polling sites
grep -on "\.\(Data\|Code\|[A-Z][A-Za-z]*\)\b" pages/<Page>*.tsx | sort -u | head -40  # fields the page reads off envelopes
```
The last grep is the frontend half of the **cross-stack contract**: every field the
page reads must exist on the backend struct with exactly that casing (json tag or
Go field name). This is where full-stack modules drift most.

**Lane C — the persistent note (if one exists)**:
```bash
cat docs/architecture/<module>.md 2>/dev/null || echo "NO_NOTE"
```
If there's a note: read the "why / decisions / traps" in it; step 3 will
reconcile it against the code. If there's no note: skip this lane, and at the end
suggest the user capture this recall as a note.

While collecting, tell the user in one line what you're doing (e.g. "checking the in-flight spec, scanning the code skeleton, and reading the architecture note in parallel").

### Step 2: Assemble the data flow (reconstruct from grep output — don't invent)

Thread the `func`/`type` results from lane B into a data flow. Identify these
node categories:
- **Entry / bootstrap**: `Main` `Service` `Linked*` `Refresh*` `Subscribe*` (how
  the system starts, how it attaches upstream)
- **Data inflow**: `On*Event` `On*Frame` (how market data / events arrive)
- **Core processing**: the core structures defined by `type` (e.g.
  `BaseAggregator`, `ModelStore`, `TrainerCore`) plus the methods operating on them
- **Output / downstream**: `Build*` `Publish*` `*Sink` `Push*` (how results leave,
  and to whom)

Frontend flow has a different shape — thread B2 into these nodes instead:
- **Inflow**: `rpc(` / `fetch(` / `new WebSocket(` call sites + the poller / `useEffect`
  that drives them (how data arrives, how often)
- **Parse**: where the envelope (`Code` / `Data` / typed fields) is unpacked
- **State**: the store / hook / `useState` that holds it
- **Render**: the component that paints it
- **Action → RPC**: user actions that call back into the backend

Full-stack modules add the **cross-stack contract table** (put it in `§二`):
```
| RPC | 后端 struct 字段 (json tag) | 前端读取字段 | 一致? |
```
One row per field the page reads; a mismatch row is a live bug or a live drift.

Every node **must resolve to a real function name plus a file name** — vague
placeholders like "something handles it here" are not allowed. If you can't pin a
node to a function name, you haven't read enough; go back and read more.

### Step 3: Three-section output (written to a md file in the working directory)

**Deliverable: generate a markdown file written into the working directory — not
merely content printed into the conversation.** What the user wants is a recall
map they can reopen and flip through, not a one-shot chat message. So:

- Default target: `architecture-recall-<module-lowercase>.md` (e.g.
  `architecture-recall-scheduler.md`). If the repo already has a
  `docs/architecture/` directory, prefer `docs/architecture/<module>-recall.md`
  so it sits alongside the note.
- After writing it with the Write tool, reply with a single line in the
  conversation — "written to <path>" — plus the file content for a quick skim.
- **Do not start any web server and do not generate Python scripts** — produce a
  markdown file and nothing else.
- If the file already exists (a previous recall), overwrite it, so it always
  holds the newest panorama.

The file content always uses this structure (this is the output contract; all
three sections are required). Headings stay verbatim (machine keys); write the content in the user's current language:

```markdown
## <模块名> 全景 —— 回忆图

### 一、它在仓库里的定位
<一句话: 这个模块在整个系统里扮演什么角色; 模块种类: 后端 / 前端 / 全栈>
<一张小框图: 上游 → 本模块 → 下游, 标清楚跟谁交互、传什么>
<归属文件 (两栈都列, 这是模块边界的权威): 后端: ... | 前端: pages/... components/...>

### 二、内部数据流
<后端流 ASCII 框图: 入口/引导 → 数据涌入 → 核心处理 → 产出, 每个节点标真实函数名>
<前端流 (前端/全栈模块): 拉取/推送 → 解析信封 → store → 渲染 → 用户动作 → RPC, 每个节点标真实函数/组件名>
<全栈模块: 跨栈契约表 | RPC | 后端 struct 字段 (json tag) | 前端读取字段 | 一致? |>
<一张「文件职责表」: 文件 | 栈 | 职责 | 核心物 (type/func/component)>

### 三、进度路线图
<从在办 spec 读到的进度, 用 [✓]/[~]/[ ] 标已落地/部分/待办, 每项一句现状>
<若有"核心未决项 / 硬骨头", 单独点出来——这往往是用户最该重新关注的>
```

Label diagram nodes and transitions in Chinese (a project convention). Prefer
ASCII box diagrams over long prose — the user has a reading difficulty, and one
diagram beats ten sentences.

### Step 4: Drift reconciliation (only when a note exists — but it matters a lot)

If lane C found a note, compare what the note claims against the reality you
observed in steps 1-2 from the code and the in-flight spec, item by item, in its own
section:

```markdown
### ⚠️ 笔记 vs 现状 (漂移点)
- 笔记说 <X>, 但代码现在是 <Y> (文件:行) —— 已变更
- 笔记提到的 <Z> 在代码里已找不到 —— 可能已删除/重命名
- 契约表: 前端读 <字段A> 而后端 struct 现为 <字段B> (json tag) —— 跨栈漂移 (全栈模块)
- 笔记归属边界列了 <文件F>, 代码里它已归 <另一模块> / 已删 —— 边界过期, 影响冒烟与 distill 路由
```

If there's no drift, say so in one line ("`笔记与代码现状一致`"). **This section is
the highest-value part of the recall** — it tells the user precisely which parts
of their memory are out of date. After reconciling, proactively ask whether they
want the note brought back in line with reality (that's distill mode).

### Step 5: Close by naming what deserves attention again

Once the panorama is drawn, don't stop at "the diagram is done". In a sentence or
two, name **the one thing the user should re-focus on right now** — usually the
"core open question / hard bone" from the progress section, or the most serious
mismatch from the drift reconciliation. That is what recall is actually for: not
merely restating, but helping the user grab the main thread again.

---
