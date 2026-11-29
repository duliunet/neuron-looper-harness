# SHIP detail — out-of-domain push, write-back, length, Stage 9 report, handoff

> Core reference (`neuron-looper-core/references/ship-detail.md`). **Read when**: the matching section of `references/ship.md` points here; heading first, that section only.

### Stage 5 — out-of-domain push

**Out-of-domain repos get an isolated branch, never the mainline (Stage 5).**
A loop scoped to one domain routinely has to touch a repo belonging to *another*
team — a backend change that requires a matching frontend edit, a shared model, a
protocol schema. Making that edit is legitimate; **pushing it to that repo's
mainline is not.** The mainline usually feeds a daily build and a review process
that other people own, and a drive-by commit from a loop they never saw lands in
their pipeline as an unexplained change.

The rule:

| Repo | Branch | Why |
|---|---|---|
| In this loop's own domain | the project's normal working branch | Owned here, gated here |
| **Outside this loop's domain** | **a dedicated branch off their mainline**, named for the ticket (e.g. `fix/<slug>-<ticket>`) | Their team decides when and whether it merges |

Then **say so where they will see it**: in the close-out comment, mention the
owning developer (`@them`) beside the branch name and state plainly what still
needs doing on their side (review, build verification, merge). A branch nobody is
told about is the same as no fix at all — worse, because it looks handled.

**Identifying the owner is a lookup, never a guess.** Commit history alone is not
enough: a repo's git author identity often has no matching account on the forge, so
an @-mention built from `git log` can silently notify no one. Resolve the owner
against the forge's member list and confirm it with the user the first time; record
the answer in the **workspace's** corpus (never in this skill) so later rounds do
not re-ask. If the owner cannot be resolved, write the branch name and the pending
work without an @-mention, and say the owner is unidentified — an unresolved
mention is a silent failure, an explicit gap is not.

The same "did not verify it" honesty applies with force here: a cross-boundary edit
is usually the one the loop is *least* able to verify (no toolchain for that stack,
no environment), so it belongs in the close-out comment's "not verified" section.

**Full push (Stage 5, after the gates are green).** "Tested" is not "shipped".
Once the gate chain is green, **every repo this round touched is pushed to its
remote — each to the branch the rule above assigns it** (own domain → working
branch; outside → its dedicated ticket branch) — the deliverable is the whole change set, not whichever repo happened to
be edited last. Before declaring SHIP, enumerate the touched repos and confirm each
one is pushed and clean; a repo left with unpushed commits is an unreported partial
delivery, and the next session will baseline against a HEAD that only exists on one
machine. Report the pushed commit per repo in the SHIP line. Never push a repo whose
gates did not run — if one repo's changes could not be verified, say so explicitly
and leave it unpushed rather than sweeping it along with the green ones.

**Merge state is a git fact.** Judge it by `git merge-base --is-ancestor <commit> <mainline>`,
never by the forge's MR status — a "merged" MR may have landed on a stacked branch. Before
merging, check the target branch is not already contained in mainline (a dead branch); if it
is, retarget first.

### Stage 5 — shared docs repo push rejected

A docs/skills repo shared by several sessions often has other sessions' **uncommitted** edits in its working tree, so `pull --rebase` / `stash` would touch work that is not yours. When the push is rejected as non-fast-forward: `git fetch`, check the incoming commits do not touch your files (`git diff --name-only HEAD...origin/<main>`), then `git worktree add --detach <tmp> origin/<main>`, `cherry-pick` only your unpushed commits there, push from the worktree, remove it, and realign the main checkout with `git reset --keep origin/<main>` (refuses instead of clobbering local edits). Never stash, reset --hard or commit other sessions' edits.

### Stage 6 — where write-back lands

- Verdicts, concluded A/B numbers and veto records **with coordinates** go to `references/case-law.md` (append-only, dated, never rewritten). `SKILL.md` receives only a red line already rewritten to stand without its evidence: no internal symbol, no incident, no commit. Runtime coordinates (repo paths, remotes, build args, owners) live in `references/repo-map.md`.
- New or changed regression cases land in `<prefix>-testcase`: the case file under the instance's case root, plus its `draft / trusted` state and the coverage-matrix row. A case added at Gate 2 is written back here in the same consolidation; a case that was retired keeps its file and last coordinates.
- Sharing the skill means shipping `SKILL.md` alone; `references/case-law.md` and `references/repo-map.md` are confidential drawers and never leave the workspace.
- Project facts — hosts, ports, node ids, versions, customer names, dated evidence — live only in a gitignored `references/<system>.local.md`; tracked and shared files carry placeholders. A write-back that would put such a fact in a tracked file goes to the `.local.md` instead.
- Shared framework-layer skills receive only rules true for every consumer; a case that holds in one product repo stays in that instance's case-law.

### Length governance

The generated skill will fatten as case law accumulates — but it now fattens in
`references/case-law.md`, not in `SKILL.md` (v17). **Neither file ever self-edits
for length** — when case law grows bloated, `neuron-looper-bg-memory` (Condense
mode) is the designated condenser: verify-before-delete, compress veto evidence to
one-liners, show the cut list. `SKILL.md` staying thin is a property of the split,
not of condensing: only lessons already rewritten to stand without their evidence
are ever promoted into it. Write this ownership line into the generated skill's
Stage-6 section.

### Stage 9 evaluation report — "📊 harness 测评报告" (v24)

After SHIP and before the handoff panel, post a prose evaluation report answering the
user's three questions: **where are we, how much changed since the starting point, and
was it good**. It lives in the terminal reply; one closing line offers a shareable page,
never auto-published. The report's name is fixed (user ruling) — write it
verbatim in the generated skill so the user can ask for it by name.

**Baseline**: the commit the user names ("the version before X") → resolve it; otherwise
the working spec's baseline-commit line. When the baseline spans several specs, one report
covers every slice of all of them. The baseline commit is printed in section 2's heading.

**Six sections, fixed order** (written in the target skill's language):

| # | Section | Content | Source |
|---|---|---|---|
| 1 | Current state | HEAD / version / pushed? · each working spec's status · pending decisions · deployment | `gitfacts.sh state <repo>` (equivalent without the script: `git log -1`) · `<version constant>` · spec state heads; deployment not checked on site → say so |
| 2 | Change volume since baseline | commits · versions · elapsed time; **production / unit tests / changelog as three separate rows** of files · +lines · −lines; top-3 files by churn | `gitfacts.sh volume <baseline> <repo> -- <production pathspec>` / `-- <test pathspec>` / `-- <changelog file>` (equivalent without the script: `git diff --shortstat <baseline> HEAD -- <production pathspec>` / `<test pathspec>` / `<changelog file>`; `git log --oneline <baseline>..HEAD`) |
| 3 | Per-version effect | `version \| what changed (plain words) \| measured before → after` | `<changelog file>` + run-archive verdicts; no A/B number → write "no A/B", never invent |
| 4 | Strengths | ≤4, each tied to one piece of evidence | section 3 + identity switch / compatibility design |
| 5 | Weaknesses & risks | `# \| issue \| severity 🔴🟠🟡`, sorted by severity | the five mandatory probes below |
| 6 | Verdict | two 10-cell bars `effect / safety` + one-line advice | advice only; the choice still goes through the discipline-7 panel |

**Section 5 mandatory probes** (an empty section means they were not run):
1. **Bugs this round introduced itself** — fixes in `git log` that repair an earlier commit of the same round; one that reached production is 🔴
2. **No real-device soak / not deployed** — changes backed only by loopback or smoke evidence
3. **Partial coverage** — fixed in one direction / one platform / one transport only
4. **Consumers not gated** — a shared path changed while downstream product lines' smoke did not run this round
5. **💸 ledger items and known taxes** — throughput tax, fallback timers and similar known costs still standing

**Rules**: every number is measured this round by command, never from session memory
(discipline 1), and section 2's commands are reproducible verbatim; a report whose
section 5 says "none" was not audited; flag any spec whose state head lags reality in
section 1; one table or ≤4 lines per section, diagrams over prose; doc-only rounds emit
sections 1–2 plus "no behavioural change". Slots: `<production pathspec>`,
`<test pathspec>`, `<changelog file>`, `<version constant>`.

### Session handoff (deployment · wrap-up · session switch)

A deployment, a "wrap up / stop here", or a decision to open a new session because the context
is long are all **session boundaries, not a milestone tail**. The user may not return to this
session, so before the turn ends:

| Signal | Do | Do not |
|---|---|---|
| Deploy / release starts | Deploy reads the `artifact` line (ship.md Stage 5 item 5), not a build number from chat. Write the deployment record (commit / version · target · mechanism · pending post-deploy checks), consolidate, state head, git sweep, resume card | Defer consolidation to "after it passes" |
| "Wrap up" / "stop here" / new session / long context | Consolidate + handoff: lessons into target skills, state head, git sweep, resume card; the spec stays in flight | Change the status to closed; archive the spec |
| "Close" / "收口" with the done-criteria met | Write the conclusion record, set the closed status; still not archived while any `⏳` row is open | Archive with an open decision |
| "Archive" / "归档" | Only when closed **and** a whole-file grep for the open marker is empty | Treat "wrap up" as "archive" |

The corpus consolidation runs from `neuron-looper-harness/references/doc-cadence.md` §2b; the
resume card states what to verify · rollback · what was deliberately not done. One screen.

Every boundary above also releases this session's advisory spec lock
(`neuron-looper-harness/scripts/spec-lock.sh release <spec>`): a claim that outlives its session
hides the spec from the next session's entry pack. An abnormal end is covered by the TTL and
`gc`; never delete another session's lock by hand.

**Status flow at every exit** (design / build / test / deployment, and whenever the user asks "where are we"): open the report with `neuron-looper-harness/references/status-report.md` — state line → table of what stayed untouched → the milestone's numbered checklist (`✓` with one number measured this turn, `□` pending, `←` on the next step and on anything that interrupts something live). The detailed report follows it. Block ④ is the 3-level workspace git sweep (`neuron-looper-harness/references/git-report.md`): scan root · depth · branch · HEAD · uncommitted · unpushed; all clean still reports the repository count.
