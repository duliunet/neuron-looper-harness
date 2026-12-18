# Update algorithm, pruning, what replaced the old tables

> neuron-looper-engineering readme reference (`references/readme.md`). **Read when**: reconciling an existing README against the code

## 4. Update algorithm (reconcile, not rewrite)

1. **Read the existing README and classify every section** by the §3 test
   (newcomer-facing vs team/loop-facing). Team-facing sections go through the §5
   pruning procedure — **destination confirmed first, pointer left behind**. A README
   with no recognizable structure gets a one-time migration onto the §3b skeleton,
   adapted to what this project is; carry content over, never discard it.
2. **Rewrite the sections this round touched** — grounded in sources ① and ③;
   mechanisms the milestone just deleted are scrubbed from the README in the
   same commit (the README extension of the family's "deleting code deletes
   its comments" discipline).
3. **Spot-audit the untouched sections** — per section, grep 2–3 key claims'
   symbols: hit → keep; drift → fix, and name the correction in the delivery
   summary ("which old section was wrong").
4. **Zero out line-number references** — one full pass; every `xxx.go:123`
   style reference becomes a symbol name.
5. **Verify the examples** — re-check every command, flag, and snippet against the
   current code; run the cheap ones. A stale example is the highest-cost defect on
   this page (iron rule 4).
6. **Deliver** — show the user a diff summary: which sections were rewritten / what
   the spot-audit corrected / **what was moved out and where it went** (§5 step 4).
   The README change ships in the same commit as the milestone or immediately after it.

## 5. Pruning an overgrown README (the common case)

Most READMEs arrive already bloated — every past round appended, nothing was ever
removed. Pruning is a normal part of the reconcile, not a special request.

**Procedure:**

1. **Classify every existing section** by the §3 test: newcomer-facing (keep) vs
   team/loop-facing (move out).
2. **Route each moved category to its home — the decision is yours, not the user's.**
   History → the repo's changelog block (create `<repo>/CHANGELOG.md` if none exists);
   verdicts → the spec docs; numbers → `runs/`. Creating a destination file is a
   normal part of the job: **do it, then say you did.** Do not stop to ask which
   filename to use — pick the conventional one for that repo.

   **The one thing that does require asking**: the content exists *only* on the
   README, it does not fit any existing destination, **and** you cannot tell whether
   it is still true. Moving text you cannot verify into a corpus file launders a
   stale claim into an authoritative-looking place. That is the case — and only that
   case — where you stop and ask. If it is verifiable, verify it and move it.

3. **Leave the pointer line.** One line near the top per moved category (§3 table).
   Without it, the next round re-appends the same content to the README, having no
   idea where else it could go.
4. **Report what moved**, category by category, in the delivery summary — including
   any destination file you created. The user must be able to see that nothing was
   lost, only relocated, and where it went.

**Bias when judging a borderline section: move it out rather than delete it.**
A section wrongly moved costs one pointer line and is trivially undone; a section
wrongly deleted costs evidence that may exist nowhere else. Prefer the reversible
error. **Deleting outright is only for content that is verifiably false** — a
mechanism that no longer exists, a number measured on code that is gone — and that
deletion gets named in the delivery summary too.

**Worth flagging**: a *retired* mechanism's verdict is corpus evidence (it stops the
same idea being re-proposed) but is **not** README material. It moves to the spec
document; it does not vanish.

## 6. What replaced the old tables

Earlier versions of this skill mandated a `milestone × spec` table and a
`core test status` table on the README. **Both are now out** (§3): they are
loop-facing artifacts that grow one row per round, and on a product page they push
the architecture and usage a reader came for below the fold.

- **Milestone × spec verdicts** → the spec directory. Verdict enum, evidence column,
  and the rule that vetoed/retired rows are never deleted all still apply — **in the
  spec docs**, where the next loop reads them. That corpus discipline is unchanged;
  only its location moved.
- **Gate / test results** → the milestone loop's own verdict report and `runs/`.
  A reader who wants to know whether the project is healthy is served by CI badges
  or a one-line pointer, not by a hand-maintained table that silently goes stale.

**If a project genuinely wants a status signal on its front page**, use something
that cannot rot: a CI badge, or a single line naming the last released version.
Never a hand-written green that no one re-measures.
