---
name: neuron-looper-harness
description: "Goal-driven orchestration: goal card, ground, court, route by work kind, close. 【自动档】/[auto] = minimal ask, full harness by spec order, final report; 【手动档】/[manual] or unset = brainstorm + per-slice ask (default). Manual."
---

# Neuron Looper Harness

Purpose: the orchestration entry of the neuron-looper family — goal card, grounding, court ruling, routing by kind, verification against done-criteria, closing record. Every `<prefix>-looper-milestone` ★EXPLICIT INVOKE★s it as construction Stage 3. Invoke = Stage 0.

**First screen.** First tool call of an entry: Read `references/read-budget.md` (a question one grep answers may skip it), then the project genome `<inst>/references/<prefix>.genome.md` (fallback `terms.md`) — the entry seed, before the working spec. Then run the genome-alignment preflight (one command; core `references/spec-control.md` § ALIGN): `OK` / `N/A` → continue and copy its `Genome alignment:` line into the state head; `DRIFT` / `MISSING-TERMS` / `UNPARSABLE` → align the spec's Terms rows first, no spec or code write. The one-line iron rules below bind from turn one; other files only when their read-table row fires; courts only after Gate 1 rules one.
**Small-change lane.** One grep / Read answers it → answer, no stages. Clear one-file edit, no new mechanism or contract, outside the framework base → `references/work-kinds.md` §2b, `change_tier: tweak`.
**Lite entry** — any one holds: the instance marks a local model · more than ~10 diagnosis / log-reading rounds this session · entered with a handoff card · a one-file small edit → `references/checklist-lite.md` is the whole entry.

| Stage | Do | Read |
|---|---|---|
| 0 goal card (`spec`) | write / confirm `goal-card` in the working spec head; empty goal → one goal question only | `references/work-kinds.md` §1 |
| 1 ground · Gate 1 (`spec`) | `Skill(neuron-looper-bg-memory)` (delta for later slices; coordinate → `gate1.grounding`) → restatement + convene ruling → user confirms (【自动档】: auto-accept recommended, record `节奏=自动档 assumed`) | `references/ground-and-rule.md` · `references/gate-contracts.md` · `references/gear-mode.md` |
| 2 court (only if ruled) · Gate 2 (`engineering` → `testify` → `gates`) | court → Verdict; implementation → `gate2-card` → `Skill(neuron-looper-engineering)` → on its green return the next call is `Skill(neuron-looper-testify)` (hard trigger) | `references/courts.md` · `references/gate2-handoff.md` |
| close (`ship` → `close`) | `gate3` card → verify done-criteria → close self-check (six dimensions; problem → ask with situation · difficulty · directions) → wording scan + `▶ 结论记录` + 已收口 (`self-check: clean`) → git sweep → status flow | `references/work-kinds.md` §3 · `references/status-report.md` |

Fatal rules: ① Gate 2 closes only on a real `Skill(neuron-looper-testify)` call plus `scripts/receipt-check.py <spec> --phase` OK; no call = `testify✗ not invoked`, and engineering self-runs or harness notes never stand in. Slice exit — smoke + build/deploy green → next action is the slice-exit checklist (`references/status-report.md` §3) verbatim; missing item = "缺 X，正在补". ② Gates are artifacts — no advance without the stage's `json` card in the spec; "go ahead" fixes scope, never waives a record; each S<n>'s first tool call writes its `gate1`/`gate2` cards + 状态头 当前切片, `no_power` adds a `⏳` row, close = `▶ 结论记录` + 状态头 off 施工中, spec + `.active-spec` committed at every slice exit; whoever lands a wording change cleans up the old wording in the same slice; the other side only verifies. ③ Every repository edit invokes `neuron-looper-engineering` first. ④ Two sources contradicting on a checkable fact freeze the pipeline → Contradiction Interrupt. ⑤ Seven-round diagnosis cap → blocker card, ask. ⑦ No construction before core ⑦ (`plan-confirm`). ⑥ Version `A.B.C.D` per core ⑥: fix → C+1; major → B+1, C=0; A user-only; D = commit count; once per change.
Phase header (new specs carry `receipt-schema: v81`; older dated specs get warnings only): write `阶段` at every stage entry and exit (values in parentheses above; core `spec-control-detail.md` § Phase); docs / config / tweak may go `engineering → ship` with `testify n/a` + reason; missing or unknown → set `阶段: brainstorm` and restart in the discussion lane; run `receipt-check.py <spec> --phase` at every exit.
Record headings: a slice record opens with `## S<n> … 记录` holding real content (accepted tokens: `references/gate-contracts.md` § Slice record heading).
Rest: on entering a read-table row, the next tool call is a `Read` of that file. Full text of every section: `references/orchestration.md` (heading first).

## Iron rules (one-line form; full text `references/orchestration.md` § Iron rules, `references/iron-rules.md`)

- **Subagents are unrestricted** — spawn them for any work (verification, implementation, research, review) whenever they help.
- **Independent review + evolution** — code / scripts / config changes close on an independent reviewer; the brief (`neuron-looper-engineering/references/review-brief.md`, filled, never narrowed) names **performance and elegance** beside correctness and races; a bar-count-only review is `review✗` and blocks commit/SHIP; interrupted → re-dispatched; only the user's explicit skip waives it — ordinary changes only, never a core back-end algorithm (`review-brief.md` § Skipping review); a core back-end algorithm change gets one fresh-session review; ask the user before acting on findings.
- **Surgical edit + framework reuse** — smallest edit that lands the slice; reuse framework / substrate before inventing; **no new exported or cross-file function / method, or signature change, in the framework base without the user's explicit approval**; private helper → new-code table, none hidden in a closure.
- **Batch regression ledger** — human/device-only checks dual-write to `docs/<prefix>/👀-batch-regression.md` and unify after package delivery (`references/batch-regression.md`).
- **Workspace layout** — specs `docs/<prefix>/`, evidence `runs/<prefix>/` (>5 MB or always-large → `MANIFEST.md` + gitignore), scratch `$HOME/tmp/<purpose>/<session8>`, archive under `docs/<prefix>/archive/` only (`references/workspace-layout.md`).
- **Worktree & scratch lifecycle** — a worktree is isolation, not a workspace: use it only for concurrent editors, an A/B baseline or a clean review tree; register every one in `.vscode/docs/worktrees.md` before `git worktree add`; at every exit run `scripts/workspace-hygiene.py` and report unregistered / dirty / stale rows + temp-dir owners — **report only, never auto-delete** (`references/worktree-lifecycle.md`).
- **External facts are researched, labeled and time-boxed** — local code stays the source of truth.
- **Ground before you rule** — no restatement, Motion or convene ruling from impressions.
- **Standing user decisions are ground** — read the spec's standing-decisions section first.
- **Court is read-only** — implementation is a separate phase.
- **Test economy is delegated** — to `neuron-looper-testify`: every milestone Gate 2 (single-threaded too) and every tester dispatch starts …
- **Close on automated smoke** — every agent-runnable check green → `已收口`; human-only checks become a `👀 人工复看` line **and** a ledger append (`references/batch-regression.md`), never a waiting state.
- **Verdict = dismissal** — subagents retire.
- **No ground truth, no Verification court** — taste disputes go to the Design court.
- **Session handoff is a handoff, not an ending** — deployment, "wrap up / stop here", a new session, or a settled diagnosis → handoff card (`references/doc-cadence.md` §2b).
- **Wrap-up ≠ close ≠ archive** — "wrap up" defaults to consolidate + handoff and leaves the spec in flight.
- **Push scope** — before pushing, list `@{u}..HEAD` and verify every commit belongs to this batch; a foreign commit is named first or separated, never pushed silently (`references/git-report.md` §6).
- **Workspace git sweep at every exit** — a discussion-lane exit (start building / shelve) and a harness exit (Gate 2 handoff / Verdict-only stop / …
- **Process narration — the user only sees your text** — reasoning and tool calls are invisible.
- **Wording check, before and after** — specs and code text are written in neutral engineering vocabulary from the first line (platform-internals …
- **Rotate subagents past 800k context** — handoff brief first, then a fresh spawn (`references/iron-rules.md`).
- **Never poll background work** — wait for the completion notice.
- **After compaction** — never announce it or report a context number.
- **Output hygiene** — code and low-level system detail go into files, never long into chat.

## Read-on-entry table (progressive disclosure; one row per file)

| Read | When (any trigger) |
|---|---|
| `references/working-aloud.md` | first user-facing turn · entering build or test · before any recap, correction or decision panel |
| `references/gate-contracts.md` (+ `references/error-classes.md` when a gate script fails) | writing or advancing a stage card (goal / Gate 1 / plan-confirm / Gate 2 / record) · writing a slice record |
| `references/work-kinds.md` | Stage 0 goal card · Gate 2 routes a non-code slice · a task closes · code fast lane / clear edit (§2b; no preload of courts / bg-memory / initialize / milestone skill) |
| `references/gate2-handoff.md` | Gate 2 (both branches; invoked by a milestone) · fast lane (Thin path) · engineering returns green / before milestone Gate 2 testify (§ Engineering → testify handoff) |
| `references/read-budget.md` | harness entry (first tool call) · before a milestone reference file (§5) · a non-fast path before courts / case law / initialize / a milestone skill |
| `references/wording.md` | before writing or compressing any spec · before a closing record |
| `references/discussion-protocol.md` | any discussion turn (court close, Gate questions, brainstorm) · a sign-off card |
| `references/gear-mode.md` | user names 【自动档】/【手动档】 · harness / milestone entry before Gate 0 or the first question panel · standing-decisions lacks a `节奏` line |
| `references/batch-regression.md` | writing `👀 人工复看` · package/build/release delivery · user says 统一回归 / 真机回归 |
| `references/workspace-layout.md` | creating a spec / evidence / archive path · unsure which `.vscode` store to use · a nested `runs/` under `docs/` appears |
| `references/worktree-lifecycle.md` | creating or removing a worktree · closing a slice / session / handoff · temp dirs accumulate · the workspace feels cluttered |
| `references/status-report.md` | any milestone exit report · "where are we" |
| `references/git-report.md` | leaving the discussion lane (start building / shelve) · closing / handing off the harness |
| `references/ground-and-rule.md` | Stage 1 + Gate 1 (before invoking bg-memory) |
| `references/common-mistakes.md` | before Gate 1 · before the first spawn |
| `references/courts.md` | Gate 1 ruled a court |
| `references/contradiction.md` | two sources contradict (any stage) |
| `references/web-research.md` | a load-bearing fact lives outside the repo (upstream API/version, platform behaviour, known bug, standard, prior art) |
| `references/breakthrough.md` | same blocker 2–3 rounds without a verdict · stable red while local code looks right · verdict rests on a self-written parser or validator |
| `references/iron-rules.md` (§ Situational iron rules first) | a rule's scope is unclear · editing this skill · rotating a subagent · archiving evidence · `/tmp` scratch · same blocker 2–3 rounds · a background job or subagent is running · a `[checkpoint N]` injection · right after a compaction |
| `references/doc-cadence.md` | slice-end capture, consolidation, delta grounding · §2b: deployment, "wrap up" / "stop here", a new session, or a settled diagnosis before construction · §2c: a package, build or release actually delivered |
| `references/orchestration.md` (that heading only) | entry contract · trigger semantics · deliverable contract · recovery · any iron rule / stage in full |
| `neuron-looper-debug/SKILL.md` | diagnosis or verification needs an existing remote node, terminal or desktop |
| `neuron-looper-core/references/diagram.md` | explaining a call chain / root cause / design fork / UI change (draw first, then two lines) |
