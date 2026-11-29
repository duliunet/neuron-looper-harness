# Construction lane — slice, baseline, core loop, construction report

> Full text behind core `references/build.md` (condensed entry). Read only the section a row or the condensed file names — heading first, never the whole file by default.  **Read when**: the lane switch rules "construction", from Gate 0' to the Stage-3 exit report
> The core router (`neuron-looper-core/SKILL.md`) holds the one-line form of every rule here; this file holds the procedure, templates and the reasons. Never restate a rule from here in the router at full length.

## Stage steps covered by this file

The binding step chain lives in `references/build.md`; this file holds only the procedures, templates and reasons below.

**Construction lane** — Stage 3 is executed by ★EXPLICIT INVOKE★ of
`neuron-looper-harness` **unless** the slice already carries a grounding record
**or** it meets `neuron-looper-harness/references/work-kinds.md` §2b.1 (`change_tier: tweak`).
On the tweak path, invoke `neuron-looper-engineering` directly; the receipt is
`harness n/a (change_tier: tweak) engineering✓`, and no 🏗 skip token is written
(the next non-tweak slice still needs harness or a real grounding record).
Harness grounds the slice (bg-memory panorama), rules convene-or-not, aligns the
spec at its Gate 2, ★EXPLICIT INVOKE★s `neuron-looper-engineering`, writes the
grounding record into the working spec, and returns control to the milestone.
Engineering green returned by harness is the milestone's **Gate 1 only**; Gate 2
smoke and Gate 3 domain verdict remain the milestone's own. Subagents are
unrestricted: the milestone and engineering may spawn them whenever fan-out
pays; the main thread keeps adjudication, the final receipts and the gates.

**The grounding record is the skip token for an already-grounded slice.** A
`change_tier: tweak` entry is a separate shortened path, not a grounding record,
and does not skip later slices. The grounding record is a dated block harness
appends to the working spec:

```markdown
### 🏗 奠基记录 (harness)
- <date> 切片「<slice name>」: 全景 <panorama file path> · 裁决 <no court / which court> · Gate 2 spec 已对齐 · engineering 绿 <commit> · receipt harness✓ engineering✓
```

Skip rule: a record exists **for this slice** → Stage 3 invokes engineering
directly (the panorama and ruling of a slice do not change between its rounds).
No record, a new slice, or a Stage-0b calibration that invalidated the slice →
harness. The record is per slice, never per session, and never inferred: if it
is not in the spec, the slice is not grounded — a bare "continue" is not
evidence of grounding.

**Mechanical skip-credential check (every construction-lane entry, before any code edit):**

```bash
grep -F "切片「<this slice>」" <working spec> | grep -F "receipt harness✓"
```

- Empty output → unless the slice meets work-kinds.md §2b.1 (`change_tier: tweak`),
  the next tool call must be `Skill(neuron-looper-harness)`; no Edit / Write /
  code-changing Bash before it. On the tweak path, invoke engineering directly and
  record `harness n/a (change_tier: tweak) engineering✓` in the construction report;
  do not write a 🏗 skip token.
- Non-empty output → engineering may be invoked directly.
- Found after edits already started → invoke with the spec + existing diff and
  record "invoked after N edits"; never discard the changes.

### Construction gears — parameter tuning / pure refactor / paradigm rewrite / wrap-up

Single-variable A/B is the right verdict for a parameter change and a
structural killer of refactors: many variables → "no verdict power" → never
ships. The construction lane therefore runs in three gears, declared in the
spec's 【current workable item】 as `档位:`; a missing gear is a one-question
panel at Gate 0', never a guess.

| Gear | Definition | Gate 3 verdict | Single-variable granularity |
|---|---|---|---|
| **Parameter tuning** (微调) | Criterion / parameter / threshold change; semantics change on purpose | Single-variable A/B beats baseline (unchanged) | One parameter |
| **Pure refactor** (纯重构) | Structural change claiming unchanged semantics | Same data, same config: replay is **bit-identical** on `<domain equivalence metrics>` + at least one `<complexity metric>` down and none up (LOC / function count / dependency count by default) | None — equivalence is the verdict |
| **Paradigm rewrite** (范式重写) | A whole new mechanism set replacing the old one | The new paradigm is **one independent arm** A/B'd against baseline as a whole; component-level historical vetoes are leads against it, not rulings | The variable is the whole paradigm |
| **Wrap-up** | No product-code change: merge a branch, open an MR, reply to a ticket, align wording | **No ignition**: build + full unit tests green on the target branch, plus `git merge-base --is-ancestor <target commit> <mainline>` proving the commit is on mainline | None |

The identity switch (gates.md "Verdict discipline") applies to all three gears. A pure refactor whose
replay is not bit-identical is a broken refactor, not floating-point noise — it
either becomes declared parameter tuning or goes back. A wrap-up round shrinks the entry checks to the
commits the state head names and skips the tester dispatch; running the full chain for a pure
merge wastes the round.

### Slice sizing — the throttle (v19)

The failure this stops: an agent handed a working spec with N requirement items
implements all N in one pass. The output is thousands of lines that no smoke
recipe can exercise in one go, no regression set can bracket, and no user can
review — full throttle with no gear change. Construction gears (above) say *what
kind* of change a slice is; the throttle says *how much* of the spec one slice
may bite.

**Goal-driven slice spec.** The construction lane's Stage-1 spec (≤1000 chars, the
one handed to engineering) is written *from* the working spec, never *as* it:

```
goal: <one sentence — the observable outcome a user can see or a probe can measure>
covers: <1–3 items of the working spec, by item id>
done-when: <the smoke / probe that proves the goal; must be runnable by Gate 2's recipe>
regression-set: <smoke recipes of every previously landed slice this slice could break>
out-of-scope: <every other item of the working spec, by id — explicitly out, not merely unmentioned>
gear: <parameter tuning / pure refactor / paradigm rewrite>
change_tier: <tweak / slice / paradigm>  (optional; required on the work-kinds §2b.1 thin path)
```

**Stride budget (defaults; a project slot).** One slice touches ≤ 1 architecture
module (by `docs/architecture/<module>.md` §①), ≤ 5 files, ≤ ~300 net changed
lines, ≤ 1 new mechanism (RPC / looper / table / protocol frame), and is proven by
≤ 1 smoke recipe. Estimated **before** code, at Stage 1; over budget → split into
ordered slices there, never after the code exists. The change ledger at the
Stage-3 exit measures the real numbers: > 150 % of budget is a scar in the
construction report and a split lesson written into the spec.

**Working-spec item table.** The working spec keeps its requirement list as a
table `| id | requirement | status (todo / building / landed <commit>) | slice | smoke recipe |`. At
most one item is `building` at any time. The handoff panel after each slice
(discipline 7) lists the remaining `todo` items — **the user holds the throttle**:
the next slice is chosen there, never taken "while I'm in here".
**In crew mode (crew.md) the table gains a `claim` column** (v23): `role/agent · from–until ·
directories and port range`. The manager writes the claim when it issues a task brief; two
agents never hold overlapping directories or port ranges; a finished agent's row is marked
released. Cleanup routines act only on what their own claim names — a document-level lease,
no runtime required.

**Scope-creep rule.** Every change-ledger row maps to one of the slice's `covers`
ids. A row that maps to none is creep: revert it, or move it into the next
slice's spec — and report it under workarounds and scars. "While I was in there" is not a
slice.

**Gate cadence per slice.** A slice passes Gate 1 + Gate 2 (its own done-when smoke
plus the regression set) and lands its own commit before the next slice's spec is written.
Gate 3 fires per slice when the slice changes domain semantics (parameter tuning, or the
slice that completes a paradigm arm); plumbing slices with no semantic change
close at Gate 2 with regression green, and the domain verdict fires at the slice
that completes the semantic change — stated in that slice's done-when up front, so
it is preregistered rather than decided after the numbers.

### Repo sync discipline — pull before, full push after

The loop's code coordinates are only as trustworthy as the working tree they were
measured on, and its results only count once they leave the machine.

**Pull first (Stage 2, before any baseline measurement or edit).** Run `git pull`
on **every repo this round will touch** — not just the one holding the current
slice. A baseline pinned on a stale HEAD is a fabricated coordinate: the A/B
delta it later produces is attributed to this round's change when part of it came
from commits that were already upstream. In a multi-repo workspace, iterate the
sub-repos; report which ones actually moved, since an incoming change to a repo
the slice depends on can invalidate the slice itself (if it does, stop and ask —
this is a Gate-0 style re-ruling, not something to absorb silently).
Non-fast-forward / dirty tree / conflict at this point is a **stop-and-ask**, never
an auto-resolve: rebasing or stashing someone else's work unasked is exactly the
kind of hard-to-reverse action that needs the user.

**Right checkout (Stage 2).** Each touched repo is measured in the path `<inst>/references/repo-map.md` lists for it.
`git -C <that path> rev-parse --show-toplevel` must equal the working dir, and the pinned base must satisfy `merge-base --is-ancestor`
against that checkout's upstream; otherwise it is the wrong checkout or a diverged line — stop and ask, never build or ship from it.


### Upstream wiring — harness by default, GitLab on request

**Authority of sibling skills.** Stage 3 and every other ★EXPLICIT INVOKE★ of a
`neuron-looper-*` sibling resolves to the copy under this workspace's skills
root (`repo-map.md`). Do not follow a differently-named cloud or vendor copy.
Product `<prefix>-looper-milestone` text is produced only by
`neuron-looper-initialize` generate/upgrade — never hand-patched in the instance.

Discipline 5 says the milestone never *waits* for an upstream router. These two
rules say which upstream to *use* when one applies; neither weakens discipline 5.

**`neuron-looper-harness` is Stage 3 of the construction lane, not an optional
upstream.** The milestone ★EXPLICIT INVOKE★s it whenever the slice has no
grounding record in the working spec (router "Lane switch"; "Construction lane" above); harness grounds,
rules convene-or-not, aligns the spec, runs engineering, writes the grounding
record, and hands control back. The **only** skip condition is a grounding
record for this very slice — a checkable line in the spec, never an impression
that "this is just a continuation". **If harness is unavailable or the user
declines it, the loop proceeds standalone with no gate removed** — that is
discipline 5 and it still holds.

**The two-hop loss (v18).** Where the engineering call actually goes missing:
harness's Gate 2 ends with the user signing off the spec, and "you may proceed" is
read as "start editing" — the model, holding the whole context, folds engineering
into itself and never issues the Skill call. Harness therefore carries the rule of
the next tool call (after sign-off, the next tool call is `Skill(neuron-looper-
engineering)`; no code edit before it) and returns engineering's exit report to the
milestone instead of a one-line "green". The milestone checks the receipt before
writing the grounding record (discipline 4) and posts the construction report
before Gate 2 (discipline 6). Neither rule weakens discipline 5.

**When the user asks to connect their GitLab, the task source is
`neuron-looper-gitlab` (★EXPLICIT INVOKE★).** Any request of the form "pull my
issues", "what's open on GitLab", "run issue #N", or "use my GitLab
credential/key" enters through that skill: it resolves the token, derives the
project from the repo remotes, lists issues, and routes the chosen one back into
this milestone with the issue body and the target repo path as entry context.
Do **not** hand-roll GitLab API calls inside the milestone — the credential
handling, `%2F` encoding, permission-404 judgment, and issue-vs-code staleness
rule all live in that skill. The issue is a *requirement statement*, never a fact
about the code: everything it asserts about current behavior is re-verified under
discipline 1 before the slice is fixed.

**Diagnosis cap (v38)**: seven rounds on the same blocker without a decisive result → stop at the end of round seven, write a blocker card (symptom · excluded · evidence · fork · 2–3 options with cost and recommendation) into `⏳`, and ask the user; never start round eight. A round = one hypothesis + one measurement + one conclusion; re-testing with different parameters is a new round. A root-cause pivot (the claimed mechanism or fix layer changes) counts as a round; the 3rd pivot on the same symptom forces the blocker card at once. An unreproduced root cause or a 2nd pivot makes the next slice a discriminating control-group experiment (`neuron-looper-testify/references/discriminating-experiment.md`). Full text: `references/disciplines.md` of the milestone.

**Status flow at every exit** (design / build / test / deployment, and whenever the user asks "where are we"): open the report with `neuron-looper-harness/references/status-report.md` — state line → table of what stayed untouched → the milestone's numbered checklist (`✓` with one number measured this turn, `□` pending, `←` on the next step and on anything that interrupts something live). The detailed report follows it. Block ④ is the 3-level workspace git sweep (`neuron-looper-harness/references/git-report.md`): scan root · depth · branch · HEAD · uncommitted · unpushed; all clean still reports the repository count.

## Goal-anchored construction (v33)

| When | Do |
|---|---|
| Stage 1 slice spec | "covers" lists ▶ 开发计划 row numbers; take only unticked rows, mark the started row ◐ |
| Stage 3 harness | scope handed over = the slice's plan rows + the short / mid goal text they serve; the grounding record names the rows |
| after Stage 5 SHIP | tick as you finish: ◐ → ☑, evidence = commit + measured done-criteria; head "progress n / m" in sync; the status flow's progress list is this table |
| a problem | verdict red for a design reason / premise overturned / same red after 3 fixes / plan missing a module → row ⚠ + reason, spec back to 讨论中, reopen the affected goal checklist items in ▶ 目标与进度 (reason written), discuss only around the short / mid goals; rebuild after the gate holds again and the plan is updated |
