# neuron-looper-crew — moved from SKILL.md (§3, §4, §5, §6, §7)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 3. Claims — write them before dispatching

Write into the working spec's item table (or a `crew claims` block) one row per unit:

```
<unit> | <role> | <repo + worktree> | <port segment> | <evidence dir> | <files it may touch>
```

- Same repository, two units → separate worktrees.
- **One agent, one git worktree**: each unit's worktree is `$HOME/tmp/wt/<prefix>-<slice>` on branch `<prefix>/<slice>`; never two agents in one worktree. The chairman / main thread merges into the main line; remove the worktree after merge. When a worktree sits outside the workspace, use the workspace root as the scan root of the git sweep (`neuron-looper-harness/references/git-report.md`).
- Ports are split into per-unit segments; evidence directories are per unit.
- Read-only roles (debate, diagnosis) are marked read-only and hold no ports.
- No two units share a directory, a port segment or a file set. Overlap → serialize, do not
  "be careful".

## 4. Briefs — one message, all background

Send every spawn in a single message so they actually run concurrently. Use `subagent` with
`agent: "general"` and `background: true`; verify that the selected agent has the Skill tool.
Keep the returned `sessionID` for later increments, and wait for completion notifications without
polling. A specialist type may lack the Skill tool, so its harness receipt would be `✗`.

The first line is mandatory and self-contained:

```
【start <MM-DD HH:MM>】<unit> — first load <role's skill> with the Skill tool, then follow its chain.
```

Every brief also carries: source and 3–5 line summary · the claim · where to write back · delivery
form (push a fix branch, never the integration branch; report branch + commit) · iron rules (touch
nothing outside the claim; do not spawn further subagents; temp dirs under `~/tmp/<purpose>`, never
a RAM-backed `/tmp`; never report uncompiled code as green; commit your own evidence) · current spec, superseded specs (or `none`) and wording owner (or `none`; affected specs go in the owner's claim) · the receipt
format (§6).

Role-specific additions:

- **Verifier**: build your own baseline from raw data first, **without reading the implementation**;
  then write assertions. End with "risks still open this round".
- **Debate**: both sides get the same field evidence including the manager's own inference, labeled
  as inference; read-only; at most 7 rounds.
- **Tester**: run only the cells the tier card names; never widen to the full set; report ends with
  the routed-findings table.
- **Ops diagnosis**: read-only against the live system; no restarts, no writes, no cleanup of
  someone else's resources.

Nested spawning: a subagent cannot load this skill's spawn path (the platform's nesting depth is 1
by default). If a role needs a court, the main thread convenes it — never instruct a subagent to
"open a court".

## 5. Adjudication — one at a time, never a relay

As each report lands: review that delivery in the main thread (code review is never outsourced),
then re-verify the load-bearing number yourself by a third path. Two sides disagreeing is the
highest-value lead — chase the delta, never harmonize it into "roughly consistent"
(`neuron-looper-crew/references/crosscheck.md` §4, five steps). When they conflict, whoever brings field evidence
wins; if neither does, measure it yourself. The same red surviving three different fixes stops the
round and raises a blocker card.

## 6. Receipt and report

Record in the working spec's grounding / Gate 2 line: `crew✓ <n> units · <m> agents`, plus who
found what and by which method. `✗ not invoked` is an honest value; a bare `✓` is not.

The closing report is one table — `unit | kind | role | session | claim | receipt | result | gate` —
then one line for what was not dispatched and why, and one line for queued units.

## 7. Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Bundling several issues into one prompt | One verdict for several claims; gates are per slice |
| Spawning an extra agent "to double-check" | It has no independent task, so it nods along at double cost |
| Letting the verifier read the implementation before writing assertions | Assertions become a mirror; wrong together, green forever |
| Serial spawning (verifier waits for the developer) | The second mover is dragged along; independence goes to zero |
| Main thread coding "because it is faster" | Then nobody is reviewing; the manager role disappears |
| Using the crew as a reason to skip harness / testify / the construction report | Execution style and process discipline are orthogonal |
| Dispatching without claims | Two agents on one port or one worktree; the first one finished cleans up the other's run |
