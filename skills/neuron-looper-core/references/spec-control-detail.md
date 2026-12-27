# Spec control — load, calibrate, audit

> Procedures for `spec-control.md`. Follow its stage order and the core SKILL.md stops. Fetch only the triggered section.

### Gate -1 — corpus freshness audit

For every symbol (constant / method / mechanism name) this slice will rely on:

| State | Criterion | Action |
|---|---|---|
| Live | defined in current code and actually called | enters the active-mechanism table |
| Tombstone | only comments / skills / log strings mention it | dropped from the corpus, added to the sweep list |
| Dead | neither definition nor mention | discard the lead |

The project's changelog is a lead index only — "added X" in an old entry does not mean X exists today. Then run the veto-record coordinate check below.

### Spec state head + pending-decisions queue (v23)

Two fixed blocks near the top of the working spec turn it into the durable
control state the loop resumes from — after a compaction, a new session, or an
editor overwrite. Borrowed from durable-state control planes: if the resume
point lives only in conversation memory, it does not exist.

**State head — rewritten at every stage/gate exit** (also by harness when it
grounds a slice and when it returns). Reading it is the first act of Stage 0;
nothing in the spec body overrides it:

```markdown
## ▶ 状态头 (每个阶段出口重写 —— 断点续跑与上下文压缩的唯一锚点)
| 状态 | 讨论中 / 暂停 / 施工中 / 已收口 / 搁置 (v38: 状态不是车道; 只有 施工中 + 当前可开工项 才进施工态, 其余全走讨论态) |
| 阶段 | brainstorm / spec / engineering / testify / gates / ship / close (只填当前一个; 旧 `阶段规则` 作别名接受) |
| 目标进度 | 短期 x% · 中期 y% · 长期 z% (详见 ▶ 目标与进度; 短期 ≥90% 且三硬项勾上才许问开干) |
| 当前切片 | <切片名> · 档位 · 分支 / commit |
| 节奏 | 自动档 / 手动档 (缺省手动档; gear-mode 档位开关 — 不是切片的 `档位` / `gear`, 也不是 `change_tier`; 每次重写状态头都保留) |
| 走到哪 | <阶段链位置, 例: Gate 2 冒烟两臂已跑, Gate 3 未点火> |
| Genome alignment | Copy the checker verdict. Only OK permits advancement. |
| 下一步 | <一句话, 下一次工具调用要做什么> |
| ⏳ 待你决定 | <n> 项 (见 ⏳ 节) / 无 |
| 最近证据 | <runs/ 路径 · commit · 判决表所在节> |
| Campaign summary | (optional · multi-round campaigns only) <track-id> · Multi-round campaign: on · <done>/<total> (<fixed-denominator basis>) · estimated <k> rounds left |
```

**Optional round ledger** (only when `Multi-round campaign: on`, an active ledger exists without `Multi-round campaign: off`, or advancing by rounds; single-round slices and tweaks omit both `Campaign summary` and the ledger): a `## ▶ Round ledger` table right after the state head (append-only; distinguishes `round-end` rows from non-counting `replan` event rows; written before the exit commit). After compaction or in a new session, filter by the active `Track` (track ID) to read the latest valid `round-end` row, all open item IDs + active re-verification constraints, and the last 3 valid `round-end` remaining-round estimates (never blindly read the last two lines). Tier R reads `Campaign summary` directly from the state head. Full rules: `neuron-looper-harness/references/round-convergence.md`.

### Phase → next action

When spec writes are authorized, maintain exactly one `阶段` value in the state head on
entering a phase and at its exit. `状态` is the lifecycle and the only lane-switch input;
`阶段` is the next-action routing hint. `阶段规则` is accepted as a legacy alias on read
and is rewritten to `阶段` on the next authorized spec write. The field is an
agent-maintained hint, not proof a phase or test ran. Missing, unknown or duplicate
values mean no automatic hint and a restart: set `阶段: brainstorm` and re-enter the discussion lane
(`neuron-looper-harness/scripts/receipt-check.py <spec> --phase` warns); never guess from prose. Read-only tasks must not modify the spec just to populate it.

| Phase | Enter when | Next artifact | Next call |
|---|---|---|---|
| `brainstorm` | Gate 0 discussion / six questions / veto | veto record + slice-spec draft | `<prefix>-brainstorm` |
| `spec` | direction settled, writing the plan | `gate1` + `plan-confirm` + slice spec | harness `gate-contracts.md` · core `build.md` |
| `engineering` | the `gate2` card is written | change + change report + independent review | `neuron-looper-engineering` |
| `testify` | change is green, verification due | testify plan + smoke / regression record | `neuron-looper-testify` |
| `gates` | smoke green, verdict due | `gate2-record` + Gate 3 verdict | core `gates.md` |
| `ship` | `gate3` pass, or the docs / config / tweak shortcut from `engineering` (`testify n/a` + reason) | version / build / delivery record | core `ship.md` |
| `close` | delivery done | conclusion record + closed + archive | core `ship.md` |

**Who updates it.** Only the agent that opens a phase writes `阶段` — at phase entry and
at its exit — and the same agent keeps `状态` in step. A reviewer never edits the spec.
The next entering agent verifies both rows; restart as above for missing, stale or conflicting markers.
Recheck cards or ask before proceeding and correct the row on the next authorized write.

**Rollback.** A failed independent review, a red testify / smoke, or a red Gate 3 sends
`阶段` back to `engineering`. A user pause or shelve keeps `阶段` and sets `状态` to
`暂停` / `搁置`. Never advance a phase without that phase's artifact (`goal-card` /
`gate1` / `plan-confirm` / `gate2` / `gate2-record` / `gate3`); `receipt-check.py --phase` checks the chain.

Legacy mapping for reads: `entry` → `spec`, `discussion` → `brainstorm`, `build` →
`engineering`. Write canonical values. Check the phase and explicitly read the relevant rules. After required verification and deployment pass, complete the slice-exit checklist before starting another slice.

**Pending-decisions queue — every question to the user is a row first, a panel
second.** Discipline 7's panel is the *display* of one row; the row is what
survives the user walking away. Harness's "recap before you ask" is generated
from this table plus the state head, never from memory:

```markdown
## ⏳ 待你决定
| # | 问题 | 为什么要你定 (改哪段代码 / 不定的后果) | 选项 | 提出于 (阶段·日期) | 状态 |
```

Rules: a row is written **before** the panel is shown; an answered row moves its
decision into the standing-decisions list (★ 用户既有决定清单) and is struck
through here, never deleted; an agent that asks a question already answered in
the standing list has produced a process incident (existing rule) — an agent
that shows a panel with no row here has produced the same incident.

**Exception — closed spec**: the next-goal brainstorm invitation after formal `close`
(`neuron-looper-harness/references/round-convergence.md` §6) is a question about the
**next** goal, not an open item of the closed spec; it is asked without writing a `⏳` row.

### Loading and writing (one file, progressive reading)

- **One spec, one file** (no `body/<model-id>/` split, no `整理模型` row).
- **Resume blocks first.** Every model reads the state head, goals, current slice, pending and
  standing decisions, then targets history as needed; no model-version or stamp-based gating.
  If the state head is missing, read the file once and establish one when writing is authorized;
  the sensitive-line loading guard below takes precedence over a full read. A truncated
  snapshot is not evidence that omitted sections are empty; read the source before deciding.
- **Writes** go directly into the one file: new records go under `## 追记 (<stage>)` or the
  matching section; no copies and no handover/restamped duplicates.
- **Patrol scan** reads two rows per file and then opens the chosen one's resume blocks:

  ```bash
  for f in .vscode/docs/<prefix>/spec-*.md; do echo "$f"; grep -m2 -E '^\| *(状态|下一步) *\|' "$f"; done
  ```

**Sanitize list** (any write): passwords / tokens / keys → `<凭据>`; real account
IDs and user names → `<账号>`; internal host addresses, host numbers and share paths →
`<测试机>` / `<共享路径>`; wording on the project's corpus-safety list (project-rules) →
neutral forensic-engineering terms. Decisions, issue numbers, file coordinates, symbol
names and commits all stay.

The sanitize list applies to every write; the loading guard below limits how a
sensitive line is read.

### Session spec lock (advisory, optional, v61)

Optional: only needed when several agent sessions may work in one workspace at once; a
workspace with one session at a time can skip every step in this section.

One spec, one working session. The claim is a JSON file beside the spec, not a lock on the spec
itself: `<spec-dir>/.spec-locks/<spec-stem>.json`, carrying `owner` · `specPath` · `prefix` ·
`updatedAt` · `expiresAt` · `pid` · `host`.

Run `prune` (alias `gc`) before acquiring. Verify release at every exit. Same CLI on all hosts (Python 3.8+ stdlib), self-test `python3 <skills>/neuron-looper-harness/scripts/spec-lock.test.py`.

Acquire at Stage 0, once the working spec is settled and before the lane switch:

```bash
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py acquire <spec> [--ttl 1800] [--force]
```

- **Owner** — pass a stable `--owner` or set `NEURON_LOOPER_SESSION`.
- **Conflict**: another owner's live lock refuses (exit 3); do not `--force` without the user's
  word — the refusal means another session is working that spec.
- Same owner renews; an expired lock is taken over; `--force` is the deliberate override.
- **CLI unavailable or erroring** (exit 2 (usage) → fix the call once; still failing, a traceback or no Python): the lock is advisory —
  continue without it and note `lock unavailable` in the status head.
- `heartbeat <spec>` renews with the original lease; `status [--prefix P] [--json]` lists every
  lock (expired included); `gc` drops expired ones only.

Release at close, wrap-up or session end: `release <spec>`. An abnormal end is covered by the
TTL, `gc` and `--force`, never by a promise of zero residue. A session normally holds one claim:
release the old claim when deliberately switching specs. The lock is advisory and does not prevent edits. An absent lock cannot prove the spec is unchanged.

### Veto evidence carries coordinates — and expires with the code

A mature corpus paralyzes its own loop through a built-in asymmetry: discipline 1
makes every "we can do this" conclusion perishable, while Stage 6 makes every "we
tried and it failed" permanent. Nobody tampered with the rules; the veto pile
just grows monotonically until the agent, faithfully reading it, changes nothing.
The fix is to apply discipline 1 to the vetoes too.

**Every veto record carries its coordinates** — in the spec's veto records, the
milestone's case-law section, and the brainstorm skill's idea→veto table alike:

```
date | who proposed (user / AI-inferred) | mechanism tested (file + symbol) | method coordinates (commit · data · accounting) | conclusion | revival clause
```

**Gate -1 gains a pass**: for every veto record that touches this round's
symbols, check the mechanism it tested and the coordinates it was measured under.

| Check | Standing | Effect |
|---|---|---|
| Mechanism symbol alive and unrewritten since the record; accounting still the current one | **Iron rule** | May veto |
| Mechanism rewritten or dead; accounting changed (resolution, data source, scoring) | **Lead** | May only warn ("this died once, this way"); to veto it must be re-tried this round |

A record with no coordinates is a lead by default — it cannot be promoted to an
iron rule without re-measuring.

### Loading guard — read a sensitive spec without tripping the safety classifier (Stage 0a)

> This section describes *how to read only* and deliberately gives **no example of
> triggering material** — a reference file is itself read and restated, so an example
> would plant the very thing it warns against.

Specs on a forensic / security line carry two kinds of sensitive corpus (the concrete *how*
of a low-level recovery, and a large-scale capability inventory). **Restated verbatim as a
whole block**, either can be blocked by the model-side safety classifier — the spec then
"can't be read" and the resume anchors never surface. This is a *reading* failure, not a
file problem: the trigger is dumping a whole block into the reply, not its presence on disk.
So the guard is a *reading discipline*, applied to every spec on such a line before Stage 0b:

1. **Never `Read`/`cat` the whole file.** `grep -n` the four resume blocks (state head /
   pending queue / foundation records / decided-decisions) and read only those.
2. **Never restate a block verbatim.** Report progress by *paraphrasing field values* in
   your own words (e.g. "slice X awaits Gate 2, rest blocked on MR merge"); keep any
   original table, list or recipe inside the file, out of your reply.
3. Body is grep'd point-wise per stage when needed, never dumped.
4. If such sensitive corpus is still found inlined, redact it in place per the project's
   corpus-safety rule (the `<prefix>` project-rules): move it out to a **source-of-truth
   pointer** (an issue # / a live exemplar), or split it across its requirement entries /
   into a tail reference block — decisions / issue numbers / file coordinates / field symbol
   names all stay. Add one audit line to the calibration record. Wording and placement
   change only; no settled conclusion does.

The sanitize list above already forbids carrying sensitive coordinates into a second
copy; this guard extends the same "paraphrase, never dump" discipline to *every* session
on a sensitive line and overrides the full-file read above for such specs.
### Stage 0b — Spec calibration (mandatory on the session's first invocation)

A long-lived spec is the loop's single source of truth for *where to go next*,
but it rots exactly like any other corpus. **Run a calibration pass the first
time the milestone skill is invoked in a session, before Gate -1.** It is pure
verification — never rewrite conclusions, never re-litigate settled verdicts.
Cost is minutes; the failure it prevents is designing against a fact that
expired weeks ago.

Why mandatory: a scoped finding ("N is zero *(under path A's accounting)*") can be
requoted as a global fact, and a design is then built on a premise that never
existed; a silently completed to-do makes the next session redo finished work.

Four passes, in order:

1. **Symbol liveness** — grep every switch/constant/mechanism the spec names,
   separating code lines from comment lines. Classify live / tombstone
   (comment-only) / dead (absent). A spec still discussing a dead symbol is the
   highest-value catch. Cross-check that each death already has a dated
   death-record in both the code comments and the spec.
2. **Technical assertions** — spot-check the spec's claims about *current* state
   ("X is live", "Y defaults to false", "Z only stores A/B/C") against the code.
   Watch for the inverse failure too: a spec **to-do that has silently been
   done** — that one makes the next session redo finished work.
3. **"Current value" statements** — any sentence asserting a parameter's present
   value is a snapshot with a shelf life. Verify against code; if superseded,
   mark it stale in place with the current value and a pointer to the verdict
   that changed it. **Strike through, never delete** — the historical record is
   why the value moved.
4. **Cross-reference integrity** — see the line-number rule below.

> **📌 Reference code by `file + symbol name`, never by line number.** Line
> numbers drift with every commit; symbol names are stable. Measured on a
> six-day-old spec: **20 of 20 line references had drifted** — one pointed at a
> bare `}`, another at `return 0`, while every symbol name was still correct.
> Pinning line numbers writes next
> session's misdirection into the corpus. This rule governs specs, generated
> skills, and cross-references inside code comments alike. When calibration
> finds line numbers, convert them to symbol names and re-grep each symbol to
> confirm it exists.

**Out of scope — do not "fix" these:** concluded A/B numbers carrying their own
coordinates (commit / subject / data version / config / window). Those are
*historical coordinates*, not stale facts; a reader checks the coordinates.
Rewriting them destroys purchased evidence.

**Deliverable**: report what was found to the user, append a dated calibration
section to the spec (what was audited, what was corrected, what was
deliberately left alone), and proceed to Gate -1. If calibration surfaces drift
large enough to invalidate the planned slice, stop and ask the user — that is a
scope decision, not a repair.

### Stage 0c — Requirement review + handoff recap (every invocation)

**Why**: a user returning after days should see *what the requirements are now*
without re-reading the spec. Run this on **every** milestone invocation,
including a bare progress question; for a progress question this recap *is* the
answer, with no extra pipeline.

**Evidence first**: trust only the spec's control blocks plus code / commits /
tests / run archives. A spec to-do may be reverse-stale; a "done" row may have no
evidence.

**Memory boundary (v39)**: a new session is a new start — never read prior chat
transcripts and never query the session database (the session database or chat exports) to
rebuild context; memory lives only in the spec's control blocks. If a record is
missing, ask the user or mark the evidence missing; chat history is not
engineering evidence.

**Handoff write-back (v39)**: before pausing or switching models, write into the
state head and an annotation: uncommitted files + their state (compiles / tests
pass), key measurements or veto evidence, and the next-step precondition. A
handoff that cannot be written down is a handoff defect.

1. **Rebuild the requirement board.** Sources: `▶ 目标与进度`, `▶ 开发计划`,
   `⏳ 待你决定`, `★ 用户既有决定清单`, latest commits / tests / `runs/`.
   - Mark each row `☐` / `◐` / `☑` / `⚠` with one evidence line (commit ·
     measured number · `runs/` path). A `☑` without evidence becomes
     "claimed done, evidence missing".
   - Look for four drifts: **reverse-stale** (todo already done) ·
     **duplicate/mergeable** · **orphan** (serves no goal) · **blocked**
     (dependency / pending decision).
   - Keep row numbers stable. Merge / split / drop / add only when necessary and
     append `## 追记 (入场重整 <date>)` with the reason. Never rewrite closed
     evidence or settled verdicts. Rewrite the state head's `下一步` after the
     review.
2. **Professional feedback** (≤8 lines, plain words): genuinely done with
   evidence / claimed-done without evidence / risks, dependencies, blockers /
   recommended next step plus 1–2 alternatives with cost.
3. **Memory recap** (≤10 lines): goal (short/mid) · where we stopped · the last
   2–3 user decisions · latest evidence · why the next step matters · what is
   out of scope. Reuse
   `neuron-looper-harness/references/status-report.md` and
   `discussion-protocol.md`; never invent a parallel template; no house jargon.
4. **Next-step confirmation**: write the question as a row in `⏳ 待你决定`
   first (discipline 7), then show one panel — recommended option first, each
   option states its consequence. One actionable item → say so and wait for
   confirmation (this entry recap always confirms the next step; mid-construction, discipline 7 starts a single actionable item within existing authorization, except at a manual-gear round end, which pauses). Exceptions: a bare progress question is answered without a panel; 【自动档】 auto-answers the routine next item and records `节奏=自动档 assumed` (`neuron-looper-harness/references/gear-mode.md`), unless a gear-mode "still stop and ask" bullet fires. On confirmation, move the decision into `★ 用户既有决定清单`
   and write the new `下一步` into the state head.

**Boundaries**: no spec → Gate 0 + Stage 1 create one, never spin; if Stage 0b
finds drift large enough to invalidate the slice, stop and ask — the review is
not a scope decision.

### Genome — entry seed

Refresh per `neuron-looper-harness/references/read-budget.md` §3. Legacy fallback in use → offer upgrade step 11 when the owner is present. Neither file → ask once and stop loading the spec. Headless ticks never ask and still report the seed.

Mid-discussion, if a new concept appears or a used meaning no longer matches its row: pause and ask (`references/term-pointers.md` §3). At most 5 questions this entry; the rest stay `待问`. Do not write the spec or the code until the user has answered, said 以后再问, or said 不收.

### Stage 0d — Gene scan (the session's first invocation per milestone)

**Why**: the term table is the project's genome (`references/term-pointers.md`); concepts that older specs already treat as settled but the table lacks are drift waiting to happen. At entry the model finds them and **asks the user** whether each joins the genealogy and under which parent. It never adds one itself.

**Runs** on the first invocation of a session, tiers X / D, discussion or construction lane, after the Stage 0c recap. **Does not run** in a `[manager-tick]` (no asks in a headless tick), an empty-goal bare invoke, or reply tiers Q / R.

1. Use the current entry seed (above). Header without the `类别` column (old format) → ask one question — upgrade it to the genome form (`neuron-looper-initialize` upgrade step 10) — and stop; no scan until it is upgraded. File still named `terms.md` → offer rename (upgrade step 11) as one question, then continue the scan on that file.
2. List `.vscode/docs/<prefix>/spec-*.md` not named in `已扫描的 spec`, or modified after the scan date there. Nothing new → one line `基因扫描: 无新 spec` and go on.
3. Extract candidates, honouring Stage 0a (a sensitive line is grepped by heading and definition-like sentences, never dumped). A candidate is a noun, metric, state, threshold or rule the spec defines or reuses as settled and that is absent from the table's names, former names and the `候选与不收` table. At most 8 per spec per scan; a spec over ~300 lines is read by headings plus its `术语` / `定义` / `口径` sections. Each goes into `候选与不收` as `待问` with its source (spec + section). Then list the spec in `已扫描的 spec` (`- <file> @ <date>`).
4. Ask, one candidate at a time, most-reused first, in the `references/term-pointers.md` §3 form (recommended name · one-line definition · parent(s) · category; a chain asks the parent first). At most 5 questions per entry; the rest stay `待问` and the state head's `⏳` says `还有 n 条待问`. "先别问" ends the scan for this session.
5. Write only what the user answered: 收 → a table row (Source = the answer's coordinate) and `已收→Txx`; 不收 → `不收` + coordinate (never asked again unless the user raises it); 以后再问 → stays `待问`.
6. Continue to the lane switch. The scan never blocks a user request that names its own goal.

### Document placement — specs per prefix under `.vscode`, notes in the code repo (v15)

Placement follows coupling to code, not document type (user ruling):

| Artifact | Lives at | Why |
|---|---|---|
| Architecture note `docs/architecture/<module>.md` | **the code repo** | drift reconciliation compares note vs code at one commit; discipline 2 needs note + code in the same commit; teammates pulling the repo should see it |
| Spec (`spec-*.md`, `diag-*.md`) | `.vscode/docs/<prefix>/` | deliberation layer (six questions / vetoes / 💸 ledger / grounding record), often spans repos, not product-facing |
| Runs evidence | `.vscode/runs/<prefix>/` | same as spec; `runs/README.md` stays at the root as the policy page |
| Skills | `.vscode/skills/` | the user's own corpus |

One subdir per prefix — never a flat shared `docs/`, where a stale file from
another product line can seed a wrong premise. A cross-repo
slice lives in the primary repo's prefix dir with a one-line pointer in the other.
Repos not present in the workspace park their notes at `.vscode/docs/<prefix>/architecture/`
with a "待迁回代码仓" banner until they are.

**Home-coming check (Stage 0, every invocation, deterministic).** Devices differ: the
`.vscode` repo travels everywhere via git, the code repos do not. So the milestone,
not a human, decides when a parked note goes home:

```
ls .vscode/docs/<prefix>/architecture/*.md        # parked notes?  none → nothing to do
<repo>/docs/architecture/ reachable on this device? # no → one line to the user: repo not on this device, note stays parked
yes →  cp each note into <repo>/docs/architecture/ · git rm the parked copy · strip the banner
       · rewrite every `.vscode/docs/<prefix>/architecture/<f>` reference under .vscode/ to
         `<repo>/docs/architecture/<f>` · commit both repos (messages point at each other)
       · report "N notes moved home"
```
The trigger is "code repo directory exists here", never a device name — whichever
machine first holds both `.vscode` and the repo does the move; once `.vscode` is pushed
the check is a no-op everywhere else. A note must never exist in both places.

### Whole-spec archive (project rule)

An archived spec is history, **not proof that its work is done**. A project that archives a
whole spec states the exact rule; regardless of wording, apply these guards:

- **Both conditions**: the status is the project's closed value **and** a whole-file grep for
  the open-decision marker (`待答` / `open` / the project's equivalent) returns nothing. Any hit
  keeps the spec in flight and goes into the report. The state head saying "none" is not
  enough — the head and the queue can disagree.
- **"Wrap up" is not "archive"**: "wrap up" / "stop here" / "I'll open a new session" / "the
  context is long" means consolidate + handoff (the harness's session-handoff procedure) and
  leaves the spec in flight. Archive only on an explicit archive instruction, after both
  conditions hold.
- **Reading the archive**: when the user names a historical topic and no in-flight spec matches,
  list the archive and read **only** the matching spec's conclusion record / leftovers /
  open-decision rows (read-only) to seed a new in-flight spec. Never read or edit the whole
  archived body; "archived" means "not in flight", not "done".

### Keep the working spec light

- When a slice ships, move its slice spec + construction report into `<spec name>-归档.md` beside the spec and leave a one-line pointer. The working spec keeps only: current-state audit · six questions · plan · item table · standing user decisions · 💸 ledger · veto records · calibration log · current slice · state head (including `Campaign summary`) · `## ▶ Round ledger` (multi-round campaigns) · every slice's gate cards, `gate2-record` and Gate 3 verdict (kept in the working spec itself, never replaced by an archive pointer, because the checkers read them there).
- A fixed top section **`★ 用户既有决定清单`** (standing user decisions) holds every user ruling, one dated line each. Harness reads it first; an agent asking a question already answered there is a process incident.
