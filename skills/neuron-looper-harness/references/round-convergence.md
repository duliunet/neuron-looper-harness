# Multi-round campaign convergence (on-demand)

> **Read when**: the working spec has `Multi-round campaign: on` in its state head, carries an active `## ▶ Round ledger` for the current track while the state head does not say `Multi-round campaign: off`, or the user explicitly advances a campaign round by round ("continue with round N as recommended" / discussion lays out a multi-round order). `Multi-round campaign: off` always wins (§1). **Never preload** for single-round slices, ordinary small changes, or eligible `change_tier: tweak` edits.

All user-facing text and templates are written in the user's language (`user_language` from `project.md`, or the user's most recent message when absent); this file is English-first so it stays shareable.
Every heading, row label, marker, row kind and template below is shown in its canonical English form. When writing, render it in `user_language` (an existing spec keeps the language it was written in); when reading or matching, accept every language alias listed in `neuron-looper-core/references/language.md` § Multi-round campaign aliases (Chinese aliases included). The spec state head itself (`## ▶ 状态头` and its field names) is a machine key and stays verbatim in every language (`language.md` § Machine keys).

This file is the single source of truth for multi-round convergence, stall detection, continuation prompts, and formal-close spec exhaustion. Other skills and references point here instead of duplicating rules.

---

## 1. Activation marker, precedence, and R-tier summary

### Precedence
1. **Explicit `off` wins**: state head carries `Multi-round campaign: off` → skip this file completely, even if an older ledger exists (zero token overhead).
2. **Enabled**: state head carries `Multi-round campaign: on` (inside the optional `Campaign summary` row), or — with no `Multi-round campaign` marker — an active `## ▶ Round ledger` exists for the current track.
3. **Unset + user advances by rounds**: when a discussion round lays out a multi-round order or the user asks to advance round by round, enable by adding the state-head `Campaign summary` row (`Multi-round campaign: on`) and the initial `## ▶ Round ledger` row.
4. **Otherwise disabled**: a single-round slice / small change / eligible `change_tier: tweak` with no marker and no active ledger → skip this file completely.

### State-head campaign summary (for Tier R & fast entry)
When enabled, keep one concise row inside the state head (machine key `## ▶ 状态头`; template: core `spec-control-detail.md` § Spec state head):

```markdown
| Campaign summary | <track-id> · Multi-round campaign: on · <done>/<total> (<fixed-denominator basis>) · estimated <k> rounds left |
```

Tier R (`progress_file`-only) reports read this row directly without scanning the full ledger or loading this file.

---

## 2. Recoverable round ledger (`## ▶ Round ledger`)

Sits immediately after the state head (machine key `## ▶ 状态头`), append-only (never rewrite or reorder history rows; a correction appends a new row naming the row it corrects). Slice archiving never moves the ledger, the `Campaign summary` row or historical gate evidence out of the working spec (`neuron-looper-core/references/spec-control-detail.md` § Keep the working spec light).

```markdown
## ▶ Round ledger (optional · multi-round campaigns only · append-only, never rewrite history)
| Track | Round | Row kind | Round scope and closed items (with evidence coordinates) | Open item IDs | Re-verification samples / constraints and evidence coordinates | Shelved / postponed (user's words / destination) | Estimated rounds left (basis) | Completion (fixed denominator) |
|---|---|---|---|---|---|---|---|---|
| <track> | R0 | discussion | initial order: R1 … → R2 … (items A1..Ak) | A1..Ak | <baseline samples / metrics / constraints> | shelved: <user's words> | <k> (<basis>) | 0/<k> (<basis> · excluded: <excluded scope>) |
| <track> | R1 | round-end | closed A1 (<commit/run>) · A2 still open | A2..Ak | <samples / re-verification constraints · coordinates> | — | <k1> (<basis>) | 1/<k> (<basis>) |
| <track> | R1·replan | replan | reason: <reason> · pivot to <new focus> | A2..Ak | <kept or updated constraints> | postponed: A4 → <destination> | <k1> (<basis>) | 1/<k> (<basis>) |
```

### Row kinds (distinguish round-end vs event rows)
- **`discussion` (`R0`)**: initial discussion-lane ordering, fixed item IDs, fixed initial denominator, baseline verification constraints, and user-shelved items (in the user's own words).
- **`round-end` (`R1`, `R2`, …)**: counts as a completed round. Only `round-end` rows increment the round number and enter stall detection.
- **`replan` (`R<n>·replan`)**: event row recording any departure from the initial or prior round order (reason, newly prioritized focus, postponed items, and where each postponed item goes). Does **not** increment the round number. Postponed items remain open until closed, explicitly deferred by the user, or canceled by the user.

### Compaction and new-session recovery (Stage 0 / 0c)
Never blindly read "the last two lines" of the ledger (they may belong to another track or be `replan` event rows). Instead, **filter by the active `Track` (track ID)** and read:
1. The latest valid `round-end` row for that track (plus any later `replan` row for that track);
2. All currently open item IDs (`Open item IDs`), active re-verification samples/constraints/evidence coordinates, and all deferred/postponed items for that track;
3. The **last 3 valid `round-end` rows' remaining-round estimates** for that track, to deterministically recompute stall detection (§4).

---

## 3. Single `goal-card`, fixed denominator, and round vs slice boundary

### Preserve the single `goal-card` contract
- `references/gate-contracts.md` allows **exactly one `goal-card` per spec**.
- **Never** overwrite the campaign's `goal-card` or append a second `goal-card` for a new round. Keep the spec's one campaign `goal-card` and its original `done_criteria`.
- Each round's narrowed scope goes into the **state head** (the `Next step` field / `Campaign summary`) and the **current slice card** (`gate2` / slice spec), explicitly citing the ledger round ID (`R<n>`).
- **The `Current slice` field keeps the real slice identity** (the slice the latest Gate 2 opened, `references/gate-contracts.md`). At round end, write the next action into the `Next step` field only; switch the `Current slice` field only when the next slice is authorized to start.
- Re-scope the `goal-card` only when the campaign's top-level goal itself genuinely changes (with explicit user approval).

### Fixed denominator and hard-bound residue
- At campaign start (`R0` / `R1`), assign stable acceptance-item IDs (e.g., `A1..Ak` — avoid `T01..T99` so they never collide with genome term IDs checked by `term-gate.py`) and fix the initial denominator `k` plus the excluded scope.
- At every `round-end` exit, account for every in-scope item by ID:
  - `closed (<commit / run / metric evidence coordinates>)`
  - `still open`
  - `deferred by user (<user's words>)`
  - `explicitly canceled (<reason and user confirmation>)`
- Next-round scope **must** draw first from open item IDs (and newly exposed residue tied to them).
- Any newly added scope must state its origin and explicitly log the denominator delta (`denominator k → k+m, reason: …`). Silently swapping denominators or re-baselining to manufacture progress is forbidden.

### Round vs slice boundary and write timing
- **One round may span multiple slices.** Do not append a `round-end` row on intermediate slices.
- Append a `round-end` row **only when the round closes** (round scope finished, blocked, or paused by the user).
- **Write before commit**: update `## ▶ Round ledger` and the state head (`Campaign summary` included) **before** the exit commit (`spec✓`), so both land in that commit and never leave uncommitted dirty state.
- **[auto]**: intermediate slices within a round emit only the short [remaining estimate] block, carrying the campaign completion and the estimated remaining rounds, without incrementing the round counter. At round close, the round-end closing block is folded into the [remaining estimate] block.

---

## 4. Unified stall check

All skills and references share this **one** stall definition (never define an alternate formula elsewhere):

- **Trigger**: for the same track (`Track`), **two consecutive valid `round-end` transitions** (across the last 3 valid `round-end` rows `R(a) → R(b) → R(c)`, excluding the `R0` discussion row and `replan` event rows) satisfy `R(b) ≥ R(a)` **and** `R(c) ≥ R(b)` (covers both flat and increasing remaining rounds — e.g. `2 → 2` is only 1 transition so not yet stalled; `2 → 2 → 2` or `2 → 3 → 3` is 2 consecutive non-decreasing transitions and triggers).
- **Action when triggered**:
  - If new scope was genuinely exposed, state exactly what was added and its origin (with explicit denominator delta if applicable), then re-estimate or ask the user to prioritize.
  - If **no new scope** was added, **stop and ask the user** to decide (close, pivot, or run a discriminating breakthrough experiment), in [auto] too — never bypass stall detection by changing the denominator or endlessly re-estimating.

---

## 5. Round-end closing block and recommended continuation prompt

Keep output non-redundant with `references/status-report.md`:
- Status flow `⑤` keeps the single recommended next focus.
- The round-end closing block adds **only** residue delta, fixed-denominator campaign progress, remaining rounds, and deferred/postponed status (do not repeat the full status flow).
- Slice progress (e.g. `This round x/x, 0 left`) is always separated from campaign progress (`Campaign completion`) so a finished slice never reads as a finished campaign.

```
Round-end convergence · <track> R<n>
- Item status changes: closed <ID + evidence coordinates> · still open <IDs> · newly found residue <items | none>
- Shelved / postponed: <user's deferral words · postponed items and destinations | none> · external blockers: <blockers | none>
- Campaign completion: <done>/<total> (<fixed-denominator basis> ≈ <p>% · excluded: <excluded scope>) · estimated rounds left: <k> (basis: <basis>) [stall check: normal | triggered → <note>]
```

### Which next action to recommend (five states)
Pick the state before writing any recommended message; never point at an `R<n+1>` that does not exist:
1. **Continue the current round** — the round is not finished (e.g. the turn ran out of context or steps mid-round): recommend resuming the same `R<n>` scope.
2. **Start the next round** — the round closed and open items remain: recommend `R<n+1>` with 1–3 open item IDs.
3. **Unblock** — the round is blocked: recommend the unblocking action, not a continuation.
4. **Run formal close** — no open items remain but formal `close` has not succeeded: recommend the close steps (close self-check, the conclusion record, `receipt-check.py --phase`), not another round.
5. **Closed** — formal `close` succeeded: no continuation prompt; if the spec is exhausted, the §6 invite, otherwise the closing report and follow-up.

### Recommended continuation prompt (reuses the same 1–3 item next-round scope)
- **Manual gear ([manual])**: place right after the closing block and before the next-item question panel (core discipline 7), so the user can copy-paste a scope-bearing reply instead of a bare "continue":

```
Recommended next-round message:
Continue <track> as recommended, <resume R<n> | R<n+1>>: scope <1–3 open item IDs and contents>; re-verification constraints <samples / metrics / baseline>; at round end update the ledger, the fixed-denominator completion and the rounds left.
```

- **Auto gear ([auto])**: omit the copyable chat prompt **only while the same turn keeps working** (the next tool call follows immediately). If this turn ends and returns control to the user for any reason (stop condition, blocker, stall, context or step limit, wrap-up), do **not** omit it: say plainly that this round pauses here and resumes only after the user replies, then give the recommended continuation prompt. Never write "continuing automatically / I will keep running automatically / will advance to the next round automatically" (or an equivalent) in a message that ends the turn.
- **Paste-and-run**: every recommended continuation prompt (and any recommended reply offered when a turn pauses) is a complete instruction the user can paste unchanged and start at once. Fill in the default next item IDs, the concrete action, and the acceptance criteria. No placeholders (`<…>`), open questions, or "please confirm the direction / which one do you want first". On a fork, write the single most recommended option into the copyable block; the user can name another direction separately. Only when no safe default exists and the user must decide, ask that decision on its own instead of offering a "continue" prompt the user would have to rewrite.
- **Exceptions**: the 5c exceptions apply here too (`references/gear-mode.md` 5c): closed spec → no continuation message; blocked round → unblocking recommendation; no safe default → ask that decision alone.
- **Manual gear pause**: [manual] ends the round by design; its closing message likewise never claims automatic continuation (`references/gear-mode.md` 5c).
- **Blocked round**: do **not** emit a continuation prompt; emit an unblocking recommendation instead, written to the same paste-and-run rule when the user can unblock it by replying.
- **Strict preconditions for a bare `"continue"`** (or its equivalent in the user's language): treat a bare "continue" as adopting the last recommended continuation prompt **only when all four conditions hold**:
  1. Same active track (`Track`);
  2. A recent valid recommended continuation prompt exists;
  3. Premises, baseline, and verification constraints have not changed;
  4. No higher-priority pending decision (`⏳`), blocker, or approval gate is open.
- Adopting the prompt **only locks the next round's scope** (written into state head + slice card citing the round named by the chosen next-action state (`R<n>` when continuing the current round, `R<n+1>` only when starting the next round), never overwriting `goal-card`) — it **never** substitutes for any required approval, court ruling, or gate confirmation. A user reply naming a different scope or correction always wins.

---

## 6. Spec exhausted → next-goal brainstorm invitation (single canonical rule)

**"Spec exhausted" is strictly a derived state after formal `close` succeeds** (state head status closed and phase `close`, and `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` passes). An empty plan table alone never triggers exhaustion.

All four conditions must hold simultaneously:
1. Acceptance criteria met (every planned slice and campaign acceptance item closed or explicitly canceled by the user);
2. All applicable gates PASS (`gate3` when required, `self-check: clean`, `receipt-check --phase` green);
3. Zero unresolved blockers and zero open `⏳` decisions;
4. Zero open postponed items from any `replan` row (only items the user explicitly shelved/deferred do not block).

### Action once derived
- State plainly that the spec is closed and exhausted ("this spec is formally closed and exhausted"), and emit **no** continuation prompt.
- List only **verified, still-meaningful** deferred/shelved items as candidate directions for the next goal.
- Ask through the question-panel tool (core discipline 7) with those candidate directions **plus a "Do not start now" option** and custom input allowed:
  - **Never write a new open `⏳` pending-decision row into the closed spec** — this invitation is the entry to the **next** goal, not an open item on the closed spec.
  - Do not start the brainstorm, pick a direction, or write code until the user answers.
  - The start prompt below is a template: show it only after the user picks, with the chosen direction filled in (no `<…>` left).

```
Brainstorm start prompt:
Run one brainstorm around <candidate direction / new direction>: first set the short-, medium- and long-term goals, fix the first-round acceptance items and the round order; write no code.
```
