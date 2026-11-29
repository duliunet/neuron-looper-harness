# §4 Routing an issue to a milestone, the git contract, role ownership

> neuron-looper-gitlab reference. **Read when**: playbook step ⑤ routing — and before touching any repo (role check)
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 4. Routing: issue → `<prefix>-looper-milestone`

### 4.1 Routing precedence

```
① the issue carries an explicit looper:<prefix> label
        │  → use that prefix (a label is the strongest signal, overriding repo inference)
        │ none
        ▼
② the workspace corpus has a unique mapping for that repo (§4.2)
        │  → use it
        │ none / ambiguous
        ▼
③ read the issue to judge where the change lands, form ONE recommendation
   → confirm through the §4.3 question panel
```

### 4.1b A dedicated issue-tracker project (common, and it breaks repo-based routing)

Many teams centralize issues in a **tracker project that holds no code** (often
literally named `issues`). The inference "the issue lives in repo X, so change repo
X" **fails outright**: every issue is in one repo while the changes land elsewhere.

Test: cloning that project yields no source, or the workspace has no matching
sub-directory. When it hits, **judge the target from the issue's content instead**
(a `【module】` prefix in the title, symbols and files named in the body, labels),
then confirm via §4.3. **Do not assume that because the issues live in the tracker
repo, the fix does too.**

### 4.2 Where the repo ↔ milestone map lives

**Not in this skill** — it is each workspace's own fact. Resolve in this order:

1. A mapping already recorded in the workspace's skills / `AGENTS.md` / docs
2. Naming-convention inference: repo or product prefix `xxx` → is there an
   `xxx-looper-milestone` skill? (**verify it actually exists; do not assume**)
3. Neither → ask via §4.3, then record the answer in the **workspace corpus** per §6
   so the next round hits directly

**Mark ambiguous repos as ambiguous**: when one repo carries both framework and
business layers (an aggregate service repo, say), no unique mapping exists — judge
from where the issue lands, every time, through §4.3.

### 4.3 The question panel for a miss or an ambiguity (discipline 4)

Offer 2–3 candidate milestones, **recommended one first and marked as such**, each
option stating which gate chain it implies. Enter the milestone only after the user
picks. **There is no "let me guess one and see" option** — a milestone's gates are
designed per domain, and gates from the wrong domain prove nothing.

### 4.4 ★EXPLICIT INVOKE★ (enter through harness by default)

Once routed, **call it through the Skill tool** — never "read its doc and hand-roll
the commands". Same discipline as every milestone: hand-rolling skips its gates,
liveness probes, and cleanup, and mistakes "it ran" for "it was verified".

**Default chain: this skill → `neuron-looper-harness` → the target milestone.**
Harness does the pre-work grounding, the convene-or-not ruling, and the closing
summary; the milestone still holds its complete gate chain underneath. **If harness
is unavailable or the user declines it, call the milestone directly with no gate
removed** — that is the milestone's standalone-entry discipline.

Hand the downstream loop this entry context:
- Issue number, title, full body, and the load-bearing comments
- **The absolute local path** of the target repo (needed for its project-boundary check)
- A one-line statement of this round's slice

### 4.5 The git contract handed downstream (this skill runs no git; it states the terms)

Issue-driven rounds are inherently **multi-repo** (the issue lives in repo A while
the change lands in repo B), so the sync contract must be handed explicitly to the
milestone's stage chain:

| When | Action | Why |
|---|---|---|
| Before work (before the baseline) | `git pull` **every repo this round will touch** | A baseline pinned on a stale HEAD is a fabricated coordinate; the later A/B delta credits this round with changes that were already upstream |
| After green (SHIP) | **Push everything — but split the branches**: in-domain repos to their working branch, **out-of-domain repos to a dedicated ticket branch `fix/<slug>-<issue>`, never their mainline** (§5.3b) | "Tested" is not "shipped"; an unpushed repo is a partial delivery nobody was told about, and the next baseline targets a HEAD that exists on one machine only |
| After the push | Return to §5: post the resolution comment, apply the awaiting-verification label | The comment cites commit IDs, so it must come **after** the push — reversed, it cites commits the remote does not have |

**Conflicts, non-fast-forwards, and dirty trees all stop and ask** — never auto-rebase
or stash, which disposes of someone else's uncommitted work. **Never sweep along a
repo whose gates did not run**: say so explicitly and leave it unpushed.

### 4.6 Role → repo ownership (settle it before the first push)

Every issue-driven round touches repos that belong to *someone*. Before routing,
answer two questions and record the answers in the workspace corpus (§6):

```
① What role is the user acting in?   frontend / backend / product / test
        │ unclear → ASK (one question, offer the four roles); never infer from the task
        ▼ clear
② For each repo this round will touch: does it belong to that role?
        │ yes  → in-domain: normal working branch, normal SHIP
        ▼ no   → out-of-domain (§5.3b):
            - branch off its trunk: fix/<slug>-<issue>; NEVER push main / dev / master
            - owner determinable (members ∩ committers, or user-named) → @ them in the issue
            - owner not determinable → ask the user, or post the branch name with
              a literal "owner TBD" and no @ (an unresolved mention is a silent failure)
```

**Observed**: a backend-role round pushed frontend commits straight
to the frontend repo's `dev`; the user stopped it, the commits were moved to
`fix/task-ux-406` with `--force-with-lease=dev:<tip>` (after confirming the trunk
tip carried only those commits and the branch was unprotected), and the frontend
owner was `@`-mentioned on each affected issue. Cheap to avoid, expensive to undo.

> **Precedence of terms**: if the target repo has an in-flight spec that conflicts
> with the issue, **stop and ask which governs** — never silently pick one (matching
> the milestones' contradictions-are-asked discipline). An issue fighting a spec
> usually means one of them has expired, which is exactly the moment for the user
> to rule.

---
