# Goal card, work kinds and the closing record

> neuron-looper-harness reference. **Read when**: the first turn of any request (goal card) · Gate 2 routes a slice that is not code · a task closes (record)
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, templates and reasons.

**Why this exists**: the pipeline was built for code — ground on a code panorama, hand off to engineering, close on tests and a commit. Design sessions, operations, investigations and documentation then either bend themselves into that shape or skip it, and they end leaving nothing a later session can recall. The loop that works for all of them is the same: **fix the goal, ground, agree, do, verify against the goal, record.** Only the "do" and "verify" steps differ by kind.

```
goal card ─► ground ─► Gate 1 ─► Gate 2 ─► route by kind ─► verify against done-criteria ─► record
   ▲                                          │ code → engineering (unchanged)                    │
   └──────────── later sessions recall ◄──────┴ design / ops / research / docs → §2 ─────────────┘
```

## 1. Goal card — before Gate 1, every request

**Empty-goal entry (harness Stage 0 only).** When this skill is invoked with no working spec, no named goal, and no milestone slice goal to inherit: stop after writing the goal card. The next user-visible act is the goal question panel (or the card itself if the user already named the goal in the same turn). Grounding, courts and kind routing wait for a confirmed `goal-card` marker — they are not part of entry.

**Drift check (Stage 0, optional).** If a repository path is already known: after the `goal-card` is written, grep the docs' backticked symbols and paths against the repo, **read-only**. Findings → alert the user and hang suggested rows on Gate 1 `pending` (`status: open`). Never auto-fix documentation or code. Empty-goal bare invoke with no repo skips this line.

Every request that is not a cheap question (one grep / one Read settles it) gets a goal card **in the working spec's head** before Gate 1 asks anything. No working spec → create `spec-<YYYY-MM-DD>-<topic>.md` in the project's spec directory (the milestone's doc placement rule; default `.vscode/docs/<prefix>/`; full store map `references/workspace-layout.md`) with this head:

```markdown
## ▶ 状态头 (每个 `阶段` 值的进入与出口都重写 —— 断点续跑与上下文压缩的唯一锚点)
| 状态 | 讨论中 / 暂停 / 施工中 / 已收口 / 搁置 |
| receipt-schema | v81 (新 spec 必带; 缺此行且文件日期早于 2026-12-08 的旧 spec, receipt-check 只警告) |
| 类型 | 代码 / 设计 / 运维 / 调研 / 文档 (混合 → 按类型切片, 写当前片) |
| 目标 | <一句话: 做完之后什么变了, 用户看得见的> |
| 完成标准 | <1–3 条, 每条可观测: 跑出某数 / 用户签字某节 / 某探测返回某值> |
| 不做 | <明确排除的范围> |
| 节奏 | 自动档 / 手动档 (缺省手动档; 见 `references/gear-mode.md`) |
| 下一步 | <一句话> |
| 最近证据 | <runs/ 路径 · commit · spec 节名> |
```

- Use existing `▶ 目标与进度` plan rows to fill the goal card and type. Keep the required JSON block.
- **Done-criteria are observable.** "Design is good", "deployment works" are not criteria; "the user signs the data-flow section", "the health probe returns 200 on both nodes" are.
- Gate 1's restatement quotes the goal row; every court rules against it; Gate 2's sign-off card repeats the done-criteria as its "proof" line.
- The goal changes only by the user's word; a change is a struck-through old row plus the new one, never a silent edit.

## 2. Work kinds — what "do" and "verify" mean

Route by kind. Work without repository edits stays in harness. Every repository edit, including docs-only changes, invokes engineering. Keep Gate 2 sign-off and ask before irreversible or live-interrupting actions.

| Kind | Ground on | Do | Verify (= done-criteria met) | Evidence kept |
|---|---|---|---|---|
| **Code** | panorama or §2b scoped reuse | ★EXPLICIT INVOKE★ engineering per §2b.1 | tests, review and evidence per risk tier | commit · test output · screenshots when required |
| **Design** | earlier specs and architecture notes on the topic; bg-memory too when code exists | discussion protocol turns: found → options with diagrams → one question → echo; each answer moves into ★ standing decisions | sign-off card accepted **and** a consistency pass: every done-criterion maps to a design element, no open ⏳ row, no decision contradicts a standing one | spec sections + diagrams |
| **Ops** (deploy, configure, migrate, environment) | a read-only probe of the live state, taken this turn | a runbook in the spec, one row per step: `before-probe → action → after-probe → rollback`; run step by step | every after-probe matches its expected value; rollback stated for each step that changed state | probe outputs to `runs/<prefix>/` |
| **Research** (investigate, compare, diagnose without changing anything) | **fast lane** when no repo edit: panorama *head* + related architecture-note *heads* + 在办 head (see §2a); else what is already known + the question | collect; every claim labeled live / inferred / stored with its source; disputes → Contradiction Interrupt | each done-criterion answered, or marked `unknown` with what would settle it | source list in the spec · `▶ 结论记录` |
| **Docs** | §2a for external notes, source material for repo prose | engineering for repository docs, harness for external notes | check every claim against code or a runnable example | document + checks · `▶ 结论记录` |

Rules:
- **Research may use external sources** under `references/web-research.md`: every external claim carries `[EXT]` + source, version and date, and a load-bearing claim is settled by a local reproduction or a primary source, never a blog alone.
- **Unreproduced cause → hypothesis plan.** A fix plan built on an unreproduced cause is labeled `hypothesis · confidence <low|med|high>` (high requires a repro or a live anchor), and the next slice offered is **repro-first** (no product code), shaped as a discriminating experiment (≥ 2 hypotheses, a control arm, predictions written first; testify §5d); a "start building" option may not be the recommended choice until the repro is green.
- **Mixed requests split by kind.** "Design it and then build it" is two slices: a design slice that ends signed, then a code slice. One slice never mixes a design decision and its implementation — the decision would be made inside code review.
- **Non-code kinds still close on verification**, not on "done talking". An ops slice without after-probes, a research slice with unlabeled claims, a design slice with open ⏳ rows is not closed.
- **Unknown kind → ask once**, with the table rows as options; never default to code.
- **Code fast lane (§2b)** when all §2b.1 conditions hold: direct ★EXPLICIT INVOKE★ engineering; reuse/skip full panorama when 🏗 or same-slice; merge a redundant Gate 2 panel if the user already said 开干 for the same scope; pass `change_tier` (tweak/slice/paradigm).
- **Research/docs fast lane (§2a)** when the kind is research or docs and no repository edit: three heads only; default court `none`; close on `▶ 结论记录`. Never preload a whole milestone skill, never call initialize, never open a court by default.

## 2a. Research / docs fast lane (no repo product edit)

**When it applies.** Research or external documentation without any repository edits. Repository docs always invoke engineering under §2b.1. Gate cards and human confirmation stay mandatory — this lane only thins grounding and the default court.

**Grounding (three heads, not a full bg-memory redraw).** In order:
1. existing panorama file **head** for the touched module(s) if one is on disk (title + placement lines — do not regenerate the whole panorama);
2. related architecture-note **heads** under the project's architecture path;
3. the working spec's 在办 head (`状态` / `类型` / `目标` / `下一步`).

Run the recall scan (§3) first. Do **not** ★EXPLICIT INVOKE★ `neuron-looper-bg-memory` for a full module panorama on this lane unless a head is missing and a load-bearing claim needs it — then say so in Gate 1 facts and fall back to the normal Stage 1 pass for that module only.

**Default court: `none`.** Gate 1 still posts restatement · scope · fact labels · convene ruling; the default ruling is no court → proceed after user confirm. Escalate only on the ordinary ruling-table signals (contradiction, disputed drift, design fork, unverifiable claim that needs a court).

**Close.** When done-criteria are met (or the user stops), write `▶ 结论记录` per §3. That is the deliverable anchor for later sessions.

**Forbidden on this lane (process incidents).**
- Reading a whole `*-looper-milestone` SKILL.md "to get oriented" before the three heads;
- Invoking `neuron-looper-initialize` (generate or upgrade) as a side door into the task;
- Opening a court by default, or to compensate for not reading the three heads.

**Out of lane.** Any repository edit → use §2b.1, including README and guide edits.

## 2b. Code fast lane — direct engineering + change tiers

**Purpose.** Research/docs already have a thin path (§2a). Code felt sluggish because every edit defaulted to milestone → harness (full ground) → Gate 2 panel → engineering full ring. This section names when that two-hop is skipped or thinned. Gate 1 / Gate 2 **markers and human confirmation semantics stay**; only a *second* panel that re-asks the same authorization is merged (§2b.3).

### 2b.1 When to ★EXPLICIT INVOKE★ engineering directly (no harness two-hop)

Core back-end algorithm changes (concurrency/locks/queues, protocol framing or EOF/session lifecycle, data integrity/persistence, retry/timeout/scheduling state machines, framework base) and uncertain cases require the full harness and mandatory fresh-session independent review. Treat uncertainty as core even for one line or an explicit direct request. Keep explicit user approval for framework changes and going live.

Apply this decision table top down. Direct entry still requires clear scope, resolved contradictions, the stage cards and sign-off. A named patch, a prior foundation record or a generic instruction to proceed grants no direct-entry permission.

| Scope | Route | Tests and independent review | Acceptance |
|---|---|---|---|
| Core algorithm, framework base or uncertainty | Full harness, even on explicit direct request | Full relevant suite and mandatory fresh-session independent review, no waiver | Full Gate 2 and Gate 3 |
| Eligible tweak (§2b.4) | Direct engineering permitted | Targeted unit tests and applicable self-runs, lightweight independent review for non-docs unless explicitly skipped by user | Reasoned shortcut allowed, verify frontend URL and screenshot |
| Ordinary non-tweak repository edit | Harness by default, direct only if the user explicitly invokes or requests engineering | Full relevant suite, independent review for non-docs unless explicitly skipped by user | Full gates except the documented docs/config shortcut |

Docs-only means prose without executable, script, config or contract changes. Self-review is allowed only for pure docs. Config still requires review. Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification.

Only an eligible tweak with all required inputs, genome seed and valid same-scope authorization already present may write the three blocks together. Otherwise write per stage and wait for missing decisions. Never pre-write approval. Check in order and stop on failure. Only §2b.3 permits merging a duplicate question.

Required blocks in order: `goal-card` (create or refresh as needed), `gate1` with `court: none` quoting the user's clear ask (or the prior confirmation), and `gate2` per §2b.3. After validation and sign-off the next tool call is `Skill(neuron-looper-engineering)` with the ≤1000-char spec **and** `change_tier`. Do not run a full bg-memory redraw first. Do not open a court by default.

The fast lane does not skip the genome seed: that `gate1` still carries `genome_seed` (`ground-and-rule.md` § Gate 1); a bugfix states which matched row's decision method or threshold the bug violates.

### 2b.2 Skip full code panorama redraw

Skip ★EXPLICIT INVOKE★ `neuron-looper-bg-memory` full pass when any of:

- a valid grounding record exists for this slice (reuse evidence only, never skip a required invocation),
- same-slice resume / continuation: panorama path in that record still on disk, no contradiction since, and the edit stays inside the recorded module scope → use panorama **head** + architecture-note **head** + 在办 head only (`grounding: reuse` in Gate 1 facts);
- later slice on the same module already covered by doc-cadence delta grounding (`ground-and-rule.md`).

Fall back to full Stage 1 when the note/panorama is missing, the diff includes foreign commits, a contradiction appeared, or the slice enters an untouched part of the module.

### 2b.3 Merge redundant Gate 2 confirmation (semantics kept)

Still required: the `gate2` JSON marker and a visible sign-off **card** (discussion-protocol §6) so the record is durable.

**Merge (no second panel)** when the user has already authorized the **same scope** this round with words like 开干 / go / take over / approve / 按方案改, and Gate 1 for that scope is already confirmed. Then: post the §6 card as a **report** (not a new question), quote the user's authorization inside the `gate2` marker, and proceed to engineering on the next tool call. Do **not** ask "approve / change / not now" again.

Do **not** merge when scope grew, gear/tier changed, framework substrate is touched, or the prior authorization was for discussion/research only.

### 2b.4 `change_tier` — hand to engineering (degraded loop)

Declare exactly one tier in the Gate 2 card / compressed spec:

| Tier | Fits when | Engineering must |
|---|---|---|
| `tweak` | Clear, ordinary, non-core edit, ≤2 files, ≤50 net lines, no new mechanism, no API or contract change, no integration | Apply §2b.1, retain a short review note and test evidence. No distill required |
| `slice` | Normal Gate 2 stride budget | Full engineering Stage 3 (testify plan card + independent review artifact) |
| `paradigm` | New mechanism / cross-module / gear=paradigm rewrite | Full ring + independent review; smoke per milestone |

Uncertain scope → full core rules in §2b.1. Integration always requires visible evidence.

### 2b.5 Host entry reads (less preload)

After entry seed and alignment, batch the working-spec head, this §2b and `gate2-handoff.md` (Thin path). Keep the triggered card and seed checks before `Skill(neuron-looper-engineering)`. Do **not** preload courts.md, full bg-memory, initialize, or a whole `*-looper-milestone` SKILL.md.

## 3. Closing record — what every task leaves for the next session

At close (all done-criteria met, or the user stops the task), in this order: close self-check (item 1; ask first if it finds a problem) → state head + record + wording scan (items 2–4) → the 3-level workspace git sweep (`references/git-report.md`, the status flow's fourth block) → the status flow.

1. **Close self-check** (harness close and `neuron-looper-brainstorm` exit): check the result for consistency between language versions · cross-platform use · a fallback when a script cannot run · desensitization for public release · verbosity · compatibility and elegance. Any problem → ask the user now, before anything is marked closed: one question stating the current situation and scenario, the difficulty, and 2–3 possible directions or ideas. None → `self-check: clean`, recorded in the 证据 row (harness close) or as one line in the exit confirmation / state head (brainstorm exit, which writes no `▶ 结论记录`).
2. State head: `状态` → `已收口` (or `搁置` with the reason), `下一步` → the follow-up or `无`.
3. Append the record block — the part a later session reads first:

```markdown
## ▶ 结论记录
| 目标 | <同状态头, 一句话> |
| 结果 | 达成 / 部分达成 / 未达成 —— <一句话> |
| 关键决定 | <决定 → 原因>, 每条一行, 最多 5 条 (全量在 ★ 用户既有决定清单) |
| 证据 | <commit · runs/ 路径 · spec 节名> |
| 遗留 | <没做的 / 没验的 / 下次要注意的>, 或 "无" |
```

4. Wording scan on the spec (`references/wording.md` §3) — the record is the part later sessions quote back, so it must be clean; the one-line scan result goes into its 证据 row.
5. Lessons that would change how someone works next time go to `📝 待整理` (doc cadence capture), not into the record.

**Recall scan** — a later session (bg-memory recall, a new task on the same topic) finds earlier work by reading head rows only, never whole files:

```bash
for f in <spec-dir>/spec-*.md <spec-dir>/archive/spec-*.md; do echo "$f"; grep -m4 -E '^\| *(状态|类型|目标|结果) *\|' "$f"; done
```

The file name (`spec-<date>-<topic>`) plus these rows is the index; there is no separate index file to drift out of date.
