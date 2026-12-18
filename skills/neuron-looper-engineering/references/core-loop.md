# Stage 3 — core loop: test → implement → code-review

> neuron-looper-engineering reference. **Read when**: entering Stage 3
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Stage 3 — CORE LOOP: test → implement → code-review

This is the engine. Each round is one small, coherent slice — not the whole task.
**Tier gate:** Core back-end algorithms, framework base or uncertainty require full harness and mandatory fresh-session independent review. Verify `tweak` against harness `work-kinds.md` §2b.1 and §2b.4. Only a qualifying tweak uses targeted unit tests and applicable self-runs + a short review note without testify→smoke before Stage 3 exit. Run the full relevant unit suite otherwise. Self-review is limited to pure docs. Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. Code, scripts and config still need one independent review subagent unless explicitly skipped by the user per `review-brief.md` § Skipping review. `slice` / missing → this full loop. `paradigm` → full loop + independent review mandatory.


**Why small slices:** the loop only works if a red test tells you *which* change
broke things. Bundle three unrelated changes and a failure tells you almost
nothing. Many tight rounds beat few fat ones — short blast radius per iteration
is the entire point.

Each round:

1. **TEST** — Run the real test through the project's test path (as carried by
   its `<prefix>-*-test` skill), not an improvised command. The project's test
   skill names the exact commands; typical evidence:
   - the project's white-box unit-test command for isolable pure functions, plus at
     most a single-process self-run of the new path — this is Gate 1 evidence.
   - **Real-chain smoke is not this loop's step.** Under a milestone it is Gate 2:
     ★EXPLICIT INVOKE★ `neuron-looper-testify` → ★EXPLICIT INVOKE★ the project's
     `<prefix>-*-test` skill, with its own receipt. Run standalone (no milestone), the
     same two calls apply before reporting "smoke green". Never hand-write the smoke
     from a recipe you have read — record self-runs as "already verified" on the card.

   Read the real output. Never assume green. Work test-first where a harness
   fits: adjust the failing test, then make it pass — that turns "did I break
   something" from a guess into an observation.
2. **IMPLEMENT** — Make the slice following **both** layers of skill(s) chosen in
   Stage 2: the framework / substrate conventions for anything touching shared
   infrastructure (lifecycle, RPC signatures) and the business skill for the
   contract. **Surgical by default**: prefer the smallest edit that satisfies the
   slice (point edits, localized helpers, extending an existing path) over rewriting
   large blocks or whole files; a large rewrite needs an explicit reason in the round
   note saying why a surgical edit cannot work. **Prefer framework reuse**: use
   existing framework / substrate capabilities (lifecycle wrappers, hubs, registries,
   pooling, helpers named by the project's framework skills) before inventing a
   parallel mechanism; inventing is allowed only when Stage 2 REFERENCE recorded
   evidence that the framework lacks it — a guess is not evidence. No "while I'm
   here" edits. **No new core-framework method without user review**: a new
   function / method or changed signature in the framework base (layers the
   owning milestone names) is not written until the user
   approves it — extend an existing function first, else list it `status: open`
   with name + signature + why each existing function cannot be reused, and wait
   (guard rails inside existing functions and `_test.go` helpers exempt). A same-file private helper (unexported, no existing signature changed) needs no prior approval: it gets a new-code table row (signature, call sites, why no existing function can be reused) and is reviewed at delivery. Exported, cross-file or signature-changing ones still wait. Never hide a helper in a nested closure or inner anonymous function to stay outside review.
   The house dialect is spelled out in
   `references/code-conventions.md` — write in that dialect from the first line,
   not as a cleanup pass.
3. **CODE-REVIEW (per-round)** — Gate this round's diff for elegance and
   performance. **Default to an independent reviewer** (a review subagent or
   `neuron-looper-crew/references/crosscheck.md`) for any code / scripts / config change; a
   self-review is allowed only for pure docs and must say so. The only waiver is the
   user's explicit `skip review` in the assume-bugs round below, on an ordinary change
   (`references/review-brief.md` § Skipping review). A
   subagent's clean report still needs your own check of the load-bearing claims. **After the report**, auto may resolve routine in-scope ordinary findings per harness `gear-mode.md`. Otherwise ask the user before acting, always for core, framework base or uncertain findings. list the findings in plain words with one recommendation each, then fix only what the user approved.
   For ordinary changes the SHIP-stage aggregate review follows the same rule (Stage 4 step 4); a slice the user skipped is skipped there too.
   **Assume bugs first** (once per slice, before its first independent review): assume the finished change has bugs; list the likely bug directions — where they would hide (boundaries, error and cancel paths, concurrency, state, platform differences, the parts you touched least carefully) and why. Ask the user one round: ① review with these directions (recommended) ② `skip review` — offered only for an ordinary change, never for a core back-end algorithm (definition: `references/review-brief.md` § Fresh-session final review) ③ type your own directions. Then dispatch the review with the chosen directions in the brief's `Suspected bug directions` field, or record the skip (`references/review-brief.md` § Skipping review). For core, framework base or uncertainty, keep the fresh-session brief neutral and record suspected directions separately. Auto takes the recommended review option and keeps ordinary directions in the brief. the agent never picks the skip.
   - If you want to skip a dimension at the end of a slice, you **must say "none"
     explicitly** rather than passing over it silently — that's what keeps
     "I checked it" from becoming self-deception. Follow the checklist style in
     `references/code-review-fallback.md`.
   - Run the review checklist at the end of `references/code-conventions.md`
     against the diff; a dialect drift is a finding to fix this round, not a
     style nit to defer.

   **Mindset rule (set it before you scan):** review as if **this is the last
   time anyone will look at this code**, not as "there are many slices left, move
   fast". The latter silently lowers the bar and filters out every finding that is
   "not blocking, merely inelegant"; the former is what surfaces the fixable
   duplication, redundancy, and ordering problems. **Measured lesson: per-round reviews raised almost no findings; one aggregate
   review immediately surfaced several, one genuinely needing a fix — the gap was
   mindset, not capability.**

   **Dimensions every round must scan (tick each one; say "none" explicitly when
   there's no finding — never skip silently):**
   - [ ] **wording**: did this round's diff (comments, log strings, new identifiers) or spec add
     platform-internals or other filter-prone vocabulary? Scan per
     `neuron-looper-harness/references/wording.md` §3 (file + count only) and rewrite to zero;
     external API identifiers and OS symbol names are exempt.
   - [ ] **duplication**: any 3+ line same-shape block in this round's diff that
     could become a helper? (Cross-commit counts too — last commit added
     `makeSrcHref`, this one adds `makeSrcHrefShort` at 90% overlap: catch it.)
   - [ ] **elegance**: any if/else differing in exactly one place that could
     collapse into a single expression or a parameter?
   - [ ] **CSS/HTML ordering**: are new `@media` / `@keyframes` / derived styles
     placed **after** the base styles? (Interleaving them isn't a bug but breaks
     convention and confuses the next reader.)
   - [ ] **component reuse**: does a new modal/panel reuse the existing shell
     (`ConfirmModal` / `PromptModal` should share the scrim + modal + title +
     buttons skeleton)?
   - [ ] **perf trap**: does this introduce a new aggregation on a hot path (full
     table `GROUP BY`, N×M inside a loop, a closure allocated per frame)? Cold
     paths (minute-scale report rendering, second-scale modal open, constant-scale
     lists) are exempt.
   - [ ] **contract tests follow through**: if UX or behavior changed, do the old
     assertions need updating to the new contract, plus a comment explaining
     *why the previous version was wrong*? Never silently retune an assert — it
     leaves the next reader believing the old behavior still holds.
   - [ ] **speculative abstraction (principle 1)**: did this round build an
     interface, config, or factory for a requirement that doesn't exist yet?
     Single-implementation interfaces, switches nobody asked for, forward-only
     wrappers — delete them.
   - [ ] **compatibility layer (principle 10)**: is an old path that should have
     been deleted still guarded by a flag, or an old signature kept "just in
     case"? If it genuinely hits an external contract (published endpoint /
     cross-node protocol / persisted format / consumer outside the repo), is the
     reason **written down explicitly**?
   - [ ] **stopgap / missing context (principles 1, 8)**: has a `TODO: fix properly
     later` become the plan itself? Does every deliberate workaround, kept
     duplication, or known defect carry its reason, blast radius, and removal
     condition? Build the right design now if it's known; ask if it genuinely isn't.
   - [ ] **module shape (principles 2, 3)**: any file past the project's size
     ceiling? Any protocol / persistence / view model leaking across a layer, or
     unvalidated data crossing a boundary?
   - [ ] **isolation and trust (principle 4)**: does any path read a process-wide
     "current user / case / tenant" instead of an explicit scope? Is external input
     (files, uploads, LLM output) treated as untrusted? Any secret in code, logs, or
     a response?
   - [ ] **concurrency and failure (principle 5)**: idempotent on retry? Races,
     timeouts, cancellation, and resource release handled? Any unbounded retry or
     swallowed error?
   - [ ] **frontend states (principle 6, frontend rounds only)**: loading / empty /
     error / retry / feedback covered? Can a stale response overwrite a fresh one?
   - [ ] **smoke handles (principle 6, frontend rounds only)**: (1) every interactive
     node and every node whose state a test must assert carries the module's dedicated
     anchor attribute, and the anchor table is updated in the same commit; (2) the
     module's read-only state probe exposes any state this round adds; (3) fake data is
     reachable only in development builds and proven absent from the production bundle
     (grep for what must be absent and for what must be present); (4) the anchor table
     and the code are compared by script before hand-over. Mirror of
     `neuron-looper-testify/references/ui-smoke-handles.md` §2 — change both together.
   - [ ] **observability (principle 9)**: can a failure of this change be located
     from its errors and logs, without them leaking sensitive data?
   - [ ] **reinventing the wheel (principle 7)**: does the framework or an
     existing dependency already provide what you hand-rolled (lifecycle wrappers,
     buffer pooling, concurrent maps, hubs/registries, or an already-vendored
     third-party library)? Produce evidence that you checked, not a guess that it's
     absent. A hand-rolled parallel without that evidence is a blocking elegance finding.
   - [ ] **surgical change**: is this round's diff the smallest change that lands the
     slice, or a large contiguous rewrite / whole-file replacement where a point edit
     would do? A large rewrite without an explicit round-note reason is a finding.
   - [ ] **new framework methods**: list every function / method added (or signature
     changed) in the framework base by this diff. Each one without the user's recorded
     approval is **blocking** (revert or fold into an existing function); a same-file
     private helper needs its new-code table row instead.

   Every finding takes one of three routes — fix it, record it as "knowingly not
   fixing, with a reason", or log it as debt. Choosing "fix" means a real
   IMPLEMENT plus another review pass with no new findings before it counts as
   converged (see the diagram below).

   **Findings-driven inner loop (ordinary changes)** — for core, framework base or uncertain work use the mandatory fresh-session review and main-confirm procedure in `review-brief.md` instead. For ordinary changes, review is not a one-shot gate; it
   is a convergence loop:

   ```
                ┌──────────────────────────────────────┐
                ▼                                      │
       review this round's diff                        │
                │                                      │
        ┌───────┴────────┐                             │
        │ any findings?  │                             │
        └───────┬────────┘                             │
             yes│                            no        │
                ▼                             │        │
     for each finding: fix / record as        │        │
     "knowingly not fixing + reason" /        │        │
     log as debt                              │        │
                │                             │        │
                ▼                             │        │
     real IMPLEMENT (edit the code,           │        │
     not just say so)                         │        │
                │                             │        │
                ▼                             │        │
     run TEST, confirm nothing went red       │        │
                │                             │        │
                └─────────────────────────────┘        │
                                                       │
                                        ◄──────────────┘
                                     exit the CODE-REVIEW stage
   ```

   Two hard rules:
   - **Finding something ≠ finishing the review.** Spotting a problem is only
     discovery; each one must take one of the three routes — fix / explicitly not
     fixing with a reason / log as debt → and if you chose "fix", you must
     actually run an IMPLEMENT → then review once more. Let the review converge
     until a fresh pass raises no new findings, and only then exit.
   - **"Knowingly not fixing" must carry a written reason** — never leave it
     silent. Reasons usually fall into three buckets: (a) the optimization isn't
     worth it yet, (b) the change spans modules or repos and is out of this
     round's scope, (c) it conflicts with something agreed with the user. Writing
     it down is what lets the next round verify it or the user overrule it;
     unwritten, it is indistinguishable from an oversight.
   - **Any edit after the last review pass invalidates that pass** — with one
     exception: if the only edits apply that pass's own 建议 (P2) items (no behaviour
     change beyond what the reviewer asked, no new logic files) and the tests are
     rerun green, the pass stands; note it in the receipt's `post-review` line
     (`applied 建议 #1,#3; tests rerun green`). Any 必改 / 应修 (P0/P1) fix or any
     other edit still invalidates it. Before ship or
     close, compare the last review receipt's reviewed head with the current state;
     if code changed since (beyond that exception), re-review the incremental diff (`git diff <reviewed_sha>..`)
     and record a new receipt (`neuron-looper-harness/references/gate-contracts.md`
     § Review receipt). Dispatch every review with `references/review-brief.md`.

   Counter-example (a real lesson from when this document was written): one round
   exited on "4-5 findings, none blocking"; only when the user pushed back did it
   turn out 2 clearly needed fixing (inconsistent `Args` type / progress
   misreporting). The root cause was treating "nothing blocking" as "cleaned up" —
   but **as long as a fixable item remains among the findings, the review has not
   converged.**

Repeat the round until **both** exit criteria hold:

- **Tests are green** — you ran the project's real test command (from repo-map) and read real
  passing output.
- **Code-review is clean** — the last review pass found no new finding, OR every
  finding either got a real code fix (with re-test passing) or an explicit
  "knowingly not fixing + reason" note. A bare "nothing blocking" does not count
  as clean.

Do not leave the core loop early. A half-done loop reported as finished is worse
than an honest "still red, here's why".
