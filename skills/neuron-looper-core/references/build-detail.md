# Construction lane — slice, baseline, core loop, construction report

> Procedures for `build.md`. Follow its stage order and the core SKILL.md stops. Fetch only the triggered section.

### Grounding receipts

Authorized direct entry: `harness n/a: <reason> engineering✓@<coordinate>`. Engineering green covers Gate 1 only. Main thread retains adjudication, receipts and gates regardless of delegation.

**Grounding records support evidence reuse only.** Harness appends a dated block to the working spec.

```markdown
### 🏗 奠基记录 (harness)
- <date> 切片「<slice name>」: 全景 <panorama file path> · 裁决 <no court / which court> · Gate 2 spec 已对齐 · engineering 绿 <commit> · receipt harness✓@<coordinate> engineering✓@<coordinate>
```

Before editing, verify the route and current slice receipts. Refresh stale grounding. Run targeted unit tests for an eligible tweak and the full relevant suite otherwise.
- Found after edits already started → invoke with the spec + existing diff and
  record "invoked after N edits"; never discard the changes.

### Construction gears — parameter tuning / pure refactor / paradigm rewrite / wrap-up

Single-variable A/B is the right verdict for a parameter change and a
structural killer of refactors: many variables → "no verdict power" → never
ships. The construction lane therefore runs in four gears, declared in the
spec's 【current workable item】 as `档位:`; a missing gear is a one-question
panel at Gate 0', never a guess.

| Gear | Definition | Gate 3 verdict | Single-variable granularity |
|---|---|---|---|
| **Parameter tuning** (微调) | Criterion / parameter / threshold change; semantics change on purpose | Single-variable A/B beats baseline (unchanged) | One parameter |
| **Pure refactor** (纯重构) | Structural change claiming unchanged semantics | Same data, same config: replay is **bit-identical** on `<domain equivalence metrics>` + at least one `<complexity metric>` down and none up (LOC / function count / dependency count by default) | None — equivalence is the verdict |
| **Paradigm rewrite** (范式重写) | A whole new mechanism set replacing the old one | The new paradigm is **one independent arm** A/B'd against baseline as a whole; component-level historical vetoes are leads against it, not rulings | The variable is the whole paradigm |
| **Wrap-up** | No product-code change: merge a branch, open an MR, reply to a ticket, align wording | **No ignition**: build + full unit tests green on the target branch, plus `git merge-base --is-ancestor <target commit> <mainline>` proving the commit is on mainline | None |

The identity switch (gates.md "Verdict discipline") applies to all four gears. A pure refactor whose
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
gear: <parameter tuning / pure refactor / paradigm rewrite / wrap-up>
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

**Gate cadence per slice.** Record the slice's own Gate 1 tests and green Gate 2 receipt before shipping. Outside the reasoned shortcut, run the routed smoke and regression checks and require Gate 3 pass for this slice. For work without a semantic change, use the applicable equivalence check. Preregister any later domain comparison in the completing slice's done-when. Never defer a required verdict.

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

Never wait for an upstream router. Stop and flag an unavailable required invocation. After sign-off and validated cards invoke engineering next, before code edits. Check its receipt before recording grounding. Return the complete report before milestone Gate 2.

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

## Goal-anchored construction (v33)

| When | Do |
|---|---|
| Stage 1 slice spec | "covers" lists ▶ 开发计划 row numbers; take only unticked rows, mark the started row ◐ |
| Stage 3 harness | scope handed over = the slice's plan rows + the short / mid goal text they serve; the grounding record names the rows |
| after Stage 5 SHIP | tick as you finish: ◐ → ☑, evidence = commit + measured done-criteria; head "progress n / m" in sync; the status flow's progress list is this table |
| a problem | verdict red for a design reason / premise overturned / same red after 3 fixes / plan missing a module → row ⚠ + reason, spec back to 讨论中, reopen the affected goal checklist items in ▶ 目标与进度 (reason written), discuss only around the short / mid goals; rebuild after the gate holds again and the plan is updated |
