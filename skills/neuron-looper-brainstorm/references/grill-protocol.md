# Grill-Me Interview Protocol (Relentless Decision-Tree Alignment)

> Absorbs the strengths of `/grill-me` into `neuron-looper-brainstorm`. Works on any runtime (Antigravity `ask_question` UI, or plain-text numbered cards on OpenCode / Claude Code).

## When to Engage

- `architecture` path, or any `bounded` proposal whose requirements, boundaries, or risk tolerances are fuzzy.
- Whenever the user asks to "grill me", "先问透再定", or before locking a high-stakes spec / milestone design.
- Skip on trivial `probe` questions (one factual lookup settles it).
- Draft first: unless it is a probe, write the ≤1000-char draft in chat (architecture path: also into the working spec) before the first question, using engineering Stage 1 fields (`neuron-looper-engineering/references/stages.md`: goal · observable done-condition · layer · non-goals). Answer the six questions from the repo while writing it; a `veto` or `needs-premise` stops there (no grilling). Open decisions are written as `⏳ 待你决定` rows in the working spec (create it if needed) with a recommended default, also on the bounded (chat) path; grill only those items.
- Every observable done-condition in the draft names how it will be proven (a test, a command or an observation); a line with no verification method is not a done-condition.

## Five Rules

1. **Repo-First Answering (Never Grill on Code Facts)**
   - Before asking the user anything, resolve every factual question by reading the codebase, specs, and logs.
   - Only grill the user on **intent, tradeoffs, risk tolerance, scope boundaries, and priority** — never on things the repository already answers.
2. **Dependency-Ordered Decision Tree (One Branch at a Time)**
   - Internally map the load-bearing unknowns as a dependency tree (upstream choices that collapse downstream branches come first).
   - Walk **one branch per turn** (1 question, or at most 2 tightly coupled sub-questions). Never dump a 6–10 question survey in one message.
3. **Opinionated Options with Consequences**
   - Every question must state:
     - the **recommended option first**, tagged `（推荐）` / `(Recommended)`, plus one plain-language sentence of why — or, if no option is recommendable, `本次不做推荐，因为 <one sentence>` and no fake tag;
     - **1–2 concrete alternatives** in plain words (never bare codes like `A/B/C` or `P1–P3`);
     - **What changes / breaks** under each branch (cost, reversibility, downstream impact).
   - Use `ask_question` when available and choices are structured; otherwise use a compact plain-text option card per `discussion-protocol.md` §2c. The widget / 答题卡 itself must show the `（推荐）` tag (recommended first) or the no-recommendation sentence.
4. **Assumption & Contradiction Probe**
   - Actively surface unstated assumptions ("Choosing X implies Y — is Y intentional?").
   - Cross-check every new answer against `★ 用户既有决定清单` and earlier turns in the session; call out contradictions immediately before moving to the next branch.
5. **Relentless Convergence → Shared Understanding Receipt**
   - Keep walking unresolved load-bearing branches until every branch is classified as one of:
     - `已决` (user decided, with chosen branch)
     - `代码实证` (verified in repo, with `file:line`)
     - `延后` (explicitly deferred, with trigger condition & owner)
   - Once converged, emit a 1-screen **共享认知回执 (Shared Understanding Receipt)** summarizing all load-bearing branches, then hand off directly to `§2b` (Three-layer goals & Start Gate).

## Anti-Patterns

- Asking the user what an existing function/config does instead of reading it.
- Asking open-ended "what do you think?" without a concrete recommendation.
- Batching 5 unrelated questions in one turn (forces shallow answers and hides branch dependencies).
- Stopping after 1 polite round while load-bearing edge cases remain `TBD`.
- Grilling before any draft exists: the user reacts far more precisely to a concrete draft than to open questions.
