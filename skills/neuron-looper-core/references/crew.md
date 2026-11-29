# Multi-agent crew

> Core reference (`neuron-looper-core/references/crew.md`), shared by every `<prefix>-looper-milestone` instance; project parameters live in the instance's `references/project.md` and siblings.  **Read when**: independent roles or issues can run in parallel; fan-out may be self-initiated.

## Default: fan out when it pays

The milestone **may** spawn subagents on its own when the split earns its cost. No user unlock is required. Keep the split discipline below; do not fan out a single sequential task that one worker would finish sooner.

## Four default roles

When fanning out, do not re-ask for the split — use these roles unless the user names others. The main thread is the manager: it publishes the plan and accepts results, it never writes the implementation itself.

| Role | Duty | Chain it runs |
|---|---|---|
| Product manager | ticket triage + requirement reliability (does the requirement itself stand?) | ★EXPLICIT INVOKE★ `neuron-looper-gitlab` for tickets; output goes into the working spec's item table |
| Architect | architecture-level design and build | **runs harness** (grounding → ruling → Gate 2 spec alignment → engineering) |
| Developer | plugin-side requirements and implementation | **runs harness**; framework conventions per the project's framework skills (`<prefix>-plugin-*` / `<framework>-*`) |
| Test engineer | post-build smoke and report | **runs harness**; smoke base routed by change ledger to `<prefix>-frame-test-*` |

## Four hard constraints

1. **Developer and test engineer each run harness themselves.** Dispatching subagents is an execution choice; running harness is process discipline; the two are orthogonal. "A subagent did it, so harness was skipped" is invalid. Every role returns an invocation receipt (`harness✓` / `✗ not invoked`).
2. **The main thread publishes and accepts, never builds.** Acceptance re-verifies load-bearing numbers itself instead of relaying them (verdict steps: `neuron-looper-crew/references/crosscheck.md` §4).
3. **Code review is never outsourced** — it stays in the main thread.
4. **The crew removes no gate**: Gates 1/2/3, the construction report and the change ledger all still run.

Cross-checking is a by-product, not a goal: the roles already measure the same facts from different sides (requirement rows ↔ implementation ↔ measured numbers), so a mismatch surfaces by itself. Independence rules: `neuron-looper-crew/references/crosscheck.md`. **Never spawn an extra agent just to double-check.**

Roles are trimmable — no tickets, no product manager; no architecture change, no architect — **but developer and test engineer are never dropped**: without the tester there is no independent second measurement path and the crew degrades into plain work-sharing.

## Claim column = document-level lease

In crew mode the working spec's item table gains a `认领` (claim) column: `role/agent · from–until · directories and port range`. The manager writes it when issuing a task brief; two agents never hold overlapping directories or port ranges; a finished agent marks its row released; cleanup routines touch only what their own claim names.

## Reuse agents across slices (and Teamwork / Swarm mode)

- When a native swarm board is available, run `neuron-looper-crew` §8 Teamwork mode (`references/teamwork-mode.md`): parallel authors use `share`/`branch` workspaces (readers/verifiers keep `inherit`), finished workers sleep in `waiting` and are revived via `@mention` for the next slice, quota/stall uses in-place model switching, and verified work is merged before `kill`. For independent verification pairs, use `neuron-looper-crew/references/crosscheck.md` §8 two-phase blind-then-board mode.
- Otherwise (hub-and-spoke fallback), continue the same role's agent with its returned handle (`send_message(conversationId)` / `subagent(sessionID)`); the next slice's brief is the follow-up prompt and carries **only the increment** (goal / covered items / relation to the previous slice) — the iron rules and coordinates are already in its context.
- Spawn a new one only when (a) its context passed 800k tokens (completion-notice usage; no figure → >300 min continuous work) — get a handoff brief first, per the harness iron rule "Rotate long-lived subagents at 800k context"; (b) the role changes; (c) the previous slice failed and needs a clean start.
- Why: every fresh agent re-reads the spec, the skills and the panorama from zero; the same agent's second slice is clearly faster than any new one.

## Self-driving mode — goals set by the loop, the user interrupted only when it matters

Crew mode means the work is heavy; a panel after every slice turns the user into a click-through. So the crew runs **self-driving inside one authorization card**:

1. **Authorization card, asked once at crew start** (a `⏳ 待你决定` row, then a panel): goal (which item ids, in which order) · out of scope · budget (max slices · longest single run · may it push, to which branches) · stop conditions. Approved → one dated line in `★ 用户既有决定清单`: `编队授权 <date>: …`.
2. **Inside the card the manager sets each slice's goal itself**: takes the next `todo` item in the card's order, writes the slice spec, briefs the roles. The card is the user's throttle setting: the discipline-7 handoff panel and harness's Gate-2 sign-off are **delegated to the card** between slices (task briefs say `授权卡 <date> 代签`). Every slice still passes Gate 1 + Gate 2 with its own commit and ends with a status-flow report — a report, not a question.
3. **Interrupt only for three kinds** (write the `⏳` row → status flow → panel; slices that do not depend on the answer keep going):
   - **Rule**: a framework-substrate change (discipline 0 — its four-part proposal still needs sign-off unless the card names that exact change) · anything beyond the card's budget or scope · pushing an out-of-domain repo · an irreversible step or one that interrupts something live.
   - **Design**: the veto trial returns need-premise · a verdict is red for design reasons · the same red survives 3 different fixes · the requirement itself does not stand.
   - **Must-choose**: comments / skills / spec contradict (discipline 3) · interpretations that lead to different code.
4. **Never an interrupt**: which item is next (the card says), naming, recipe choice, a run within the card's duration budget, a red that implementation can fix.
5. Card exhausted or item table done → Stage 9 assessment report + the discipline-7 panel.
