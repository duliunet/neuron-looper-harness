# Documentation Cadence (single source for every looper skill that writes documentation)

> **Read when**: a stage writes documentation, or a session hands off / deploys.


Applies to: the harness Stage 1 grounding pass, engineering's DISTILL stage, and a milestone's
tail chain (corpus sync → architecture diff → README sync). Those skills state only their own
deltas and point here; they never restate these rules (copies drift apart).
All user-facing text is written in the user's language; this file is English only so it stays shareable.

**Why this exists**: a milestone is cut into small slices so each one is cheap to verify. When
every slice also runs the full documentation chain — a grounding panorama before, lessons into
several skills after, a corpus sync, an architecture diff and a README reconcile on ship — a
slice triggers five documentation passes, and an eight-slice milestone triggers forty. Most of
the tokens go to prose, the same module's panorama is redrawn again and again, and lessons are
appended one line at a time so the documents only grow and never merge.

**The rule in one line**: every slice *captures* in a few lines; documents are *consolidated*
once per milestone.

```
per slice (cheap)                     on a consolidation trigger (expensive, once)
  append ≤ 6 lines to the spec  ───►  merge + dedupe the captured lines, then write
                                      skills / case law / architecture note / README once
```

## 1. Capture — what every slice writes

Append to one block in the working spec, named `📝 待整理` (created on first use, one sub-list
per slice, newest last). Nothing else is written for documentation purposes at slice end.

```markdown
## 📝 待整理
### <slice id> · <commit>
- lesson → <target tier>: <one line: what to do differently next time, and why>
- arch: <one line: what moved — symbol / data path / ownership — or "none">
- readme: yes (<which section>) | no
- genome: <new concept candidate | minor code↔genome drift | stale old spec noticed | none>
```

- **Lessons**: at most 3 per slice, one line each, already tagged with the tier that will
  receive it (whole-framework / this module / testing / frontend — the tiers are defined by the
  engineering skill). A lesson is only worth a line if it would change what someone does next
  time; "what the code does" is not a lesson.
- **arch**: a single line. No diagram, no note edit.
- **readme**: `yes` only when something a newcomer reads changed — public usage, a capability,
  the architecture picture, a flag. Internal refactors and bug fixes are `no`.
- **genome**: one line, capture only — a concept the genome lacks, a small code-vs-genome drift, or a stale old spec seen in passing. Nothing is written to the genome or to old specs here.
- The spec's own control state (status header, decisions, change ledger, gate evidence, veto
  records with coordinates, cost-of-inaction rows) is **not** documentation in this sense — it
  is written every slice exactly as before.

## 2. Consolidation triggers

Run the expensive chain once, over everything captured since the last consolidation, when any
of these is true:

| Trigger | Why |
|---|---|
| The milestone closes (its last slice ships, or the spec leaves the construction state) | The natural boundary |
| 5 slices have been captured since the last consolidation | A long or interrupted milestone must not leave lessons stranded in the spec, where a session reading the skills cannot see them |
| The user asks for it | The user owns the pace |
| **The user initiates a deployment, says "wrap up" / "stop here", says the context is getting long, or announces a new session** | The boundary may be the last action of the session: the next session sees only disk, so the record and the lessons must be written before the turn ends |

The `📝 待整理` block carries a one-line header, rewritten at each consolidation:
`last consolidated: <commit> · <date> · slices pending: <n>`.

## 2b. Session handoff — deployment, wrap-up, or a session switch

A user-initiated deployment, a "wrap up / stop here" instruction, or a decision to open a new
session because the context is long are all **session boundaries**. The next session sees only
what is on disk. Before the turn ends, finish the handoff.

### What each phrase means

| The user says / does | Do | Do not |
|---|---|---|
| "wrap up" · "stop here" · "I'll open a new session" · context is getting long | **Consolidate + handoff**: write the captured lessons into their target skills, rewrite the state head, run the git sweep, leave a resume card. The spec stays in flight | Do not mark the spec `已收口`; do not archive it |
| A diagnosis is settled (root cause confirmed, fix specified) and construction is next | **Diagnosis → construction handoff**: write a handoff card in the spec — final fix spec · the 2–3 source files that matter (path + symbol + why) · verification command · what was ruled out · current spec · superseded specs (or `none`) · wording owner (or `none`; whoever lands a wording change cleans up the old wording); construction starts in a fresh session (or a fresh subagent) seeded only by that card, re-entering at `gate1` + `gate2` | Do not start construction in the long diagnosis session unless the user says so |
| "close" / "收口" and the done-criteria really are met | Write the `▶ 结论记录`, set the status to `已收口`; the spec still stays in flight | Do not archive while any `⏳` row is still open |
| "archive" / "归档" | Archive only when the spec is `已收口` **and** no `⏳` row is still pending; a whole-file grep for the open marker must come back empty | Do not treat "wrap up" as "archive" — they are different actions |
| "deploy" / "上线" / "起包" — before the confirm question | **Open-gate list**: name one by one every `no_power` / `red` `gate2-record`, open `👀` / 待回归 row and recorded missing test of the specs whose commits ship — or `无未闭闸` | Do not ask "上线吗" with them buried in prose |

When the phrase is ambiguous, default to **consolidate + handoff** and say so in one line
("I'm consolidating and leaving a resume card; the spec stays in flight"). Ask only if the user
may have meant a real close.

### The handoff steps

1. **Write the boundary record** into the working spec: for a deployment — commit / version ·
   target · mechanism · pending post-deploy checks (then clear §2c's four checks before the turn
   ends); for a session switch — what is in flight,
   which files are uncommitted and whether they compile / pass tests, the key measurements, and
   the next-step precondition. A boundary with no record is not complete.
2. **Consolidate now** — apply this file's consolidation chain to the lessons captured since
   the last consolidation, at least for every module this round touched. Promote the lines into
   their target skills, merge duplicates, rewrite the header. The goal: a new session reading
   the corpus sees this round's lessons without the old spec.
3. **Rewrite the state head** — status, current slice, where in the chain, next step, and every
   pending item as `⏳` rows. The next step names the verification command and the file/symbol
   to inspect, not "see if it works".
4. **Run the workspace git sweep** (`references/git-report.md`) and commit / push the code, the
   spec and the corpus changes. Uncommitted work is invisible to the next session.
5. **Leave a resume card** at the end of the spec: deployed version or in-flight slice · what to
   verify · rollback command · what was intentionally not done. One screen; no chat history.

This checkpoint is not satisfied by "I will consolidate after the deployment passes" or "the
next session can reconstruct it": the next session reads only disk, not chat history.

## 2c. Post-deployment alignment (every time a package, build or release is delivered)

A delivered artifact turns "what is fixed / what ships / what the next tester can exercise" into
corpus that starts drifting the moment the report is written. Clearing this section is part of the
deployment, not an optional tidy-up. Four checks, in order:

1. **Timeline** — version · artifact or pipeline id · the source revision of every repo the artifact
   was built from · artifact timestamps · destination. Write it into the working spec's append
   block. Chat is not a record.
2. **Feature line** — one table: capability → shippable/testable, each row carrying a **code
   coordinate** (commit hash or branch). "Fixed" requires a commit reachable from the shipped
   branch; "not fixed" requires a search showing no commit for that module since the last
   release (`git -C <repo> log --all --since=<date> --oneline -- '*<module>*'`). No coordinate → mark `unverified`;
   never write a conclusion on memory.
3. **Reverse-verify the status heads** — for every module in the artifact, re-check each spec's
   status line against that search. A mismatch is fixed in the status head in the same change,
   with a dated "conclusion voided" note naming the old claim and the evidence that killed it.
4. **Cross-spec back-reference** — a re-verification recorded in spec B must be written back into
   spec A's status head in the same change, both pointing at each other. One-sided records are
   how the next release report ends up repeating a dead conclusion. "Handed over to X / waiting
   for a rewrite" expires on its own; unverified, it is not a fact.

5. **Batch regression ledger** — read `docs/<prefix>/👀-batch-regression.md` (or `looper-project.batch_regression`).
   Run one unified pass over every `待回归` row against this artifact (`references/batch-regression.md`):
   mark `通过` / `失败` with evidence, commit; failures open a fix slice. Closing / deploy report
   includes `batch-regression 待回归 x · 本轮通过 y · 失败 z`. Missing ledger with no prior `👀` rows → skip.

The milestone's Stage 6 line carries the pointer; a project's deploy skill may add its own
coordinates and case law, but the four checks themselves live here only.

## 3. Two exceptions that are written immediately

Waiting for the trigger is wrong when the next slice would be harmed by the delay:

1. **A trap the next slice will step on** — the lesson is about a path the very next slice
   touches, and not knowing it would make that slice fail the same way. Write it to its target
   skill now, as one line, and mark the captured line `(written)`.
2. **A misleading statement on the next slice's path** — the architecture note (or a skill)
   says something the code contradicts, exactly where the next slice will work. Correct that
   one sentence now. Do not redraw the note.

Everything else waits. "It is quick to write" is not an exception.

## 4. Grounding inside a milestone (harness Stage 1)

The first slice of a milestone that touches a module gets the full grounding pass. Later slices
on the same module use **delta grounding** instead:

```
read the architecture note  +  the `arch:` lines captured since it was last reconciled
+  `git diff --stat <note's reconciled commit>..HEAD -- <module paths>`
```

Fall back to the full pass when any of these holds:

- there is no architecture note for the module, or it carries no reconciled-commit marker;
- the diff contains commits that are not this milestone's own slices (someone else changed the module);
- a contradiction surfaced on a checkable fact (note vs code, spec vs measurement);
- the slice enters a part of the module no earlier slice of this milestone touched.

Delta grounding still produces the grounding record the pipeline expects; it records
`grounding: delta (note @<commit> + <n> arch lines)` so a reader can tell which kind ran.

## 5. How consolidation writes (so the documents stop growing by accretion)

1. **Merge first**: read all captured lines together. Lessons that say the same thing become one;
   a later lesson that overturns an earlier one replaces it.
2. **Rewrite in place, do not append**: find the section of the target that already covers the
   topic and rewrite that section. A new section is justified only when no existing one fits.
3. **The keep test**, applied to every surviving lesson: *would this change what someone does
   next time?* If not, drop it. Say how many were dropped.
4. **Growth budget**: a consolidation should leave each target no more than ~15 lines longer than
   it found it. Over budget means the target needs condensing — flag it for the condenser
   instead of squeezing the text yourself (length governance stays where the family already put it).
5. **One architecture diff per milestone**: before = the milestone's baseline commit, after =
   HEAD. Intermediate slices are not diagrammed.
6. **README only on a `readme: yes`**: if no captured slice flagged it, skip the README
   reconcile and record `README: skipped — no reader-facing change` in the spec. When it does
   run, it consumes the architecture diff from step 5 and does not re-scan.
7. **Close the block**: after a consolidation, collapse the consolidated sub-lists to one line
   each (`<slice id> · consolidated @<commit>`) and rewrite the header.
8. **Genome memory**: collect the `genome:` lines. New-concept candidates go to the user for admission
   (`neuron-looper-core/references/term-pointers.md` §3; the model never writes the genome itself).
   List for the user, without changing them: stale `待问` candidates in the genome's candidates section, and
   zombie specs still in `docs/<prefix>/` that are `已收口` with no open `⏳`. Only after the user confirms,
   move a listed spec to `docs/<prefix>/archive/` and prepend one watermark line
   `> Historical snapshot — not current truth; re-check against the genome and current code before reuse.`
   Never move or archive automatically; archived files stay read-only.

## 6. What this does not change

- Code remains the only source of truth; nothing here lets a stale note stand in for a read of the code.
- Veto records and failed verdicts are still written with coordinates, at the slice that produced them.
- The same-commit rule for deletions is not deferred: when code is deleted, its comments and every skill that mentions it are updated in that commit. That is a correctness fix to the corpus, not a captured lesson.
- Gates, smoke runs and review loops are untouched — this file is only about prose.
- The standalone uses of the recall, distill and README skills (a user asking for a panorama, a
  note update, or a README refresh) run in full; the cadence governs only the automatic
  per-slice invocations.
