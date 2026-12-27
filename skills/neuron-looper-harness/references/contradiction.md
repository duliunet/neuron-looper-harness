# Contradiction Interrupt

> neuron-looper-harness reference. **Read when**: two authoritative sources disagree on a checkable fact — at any stage, including inside engineering
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, contracts and reasons.

## Contradiction Interrupt — resolve or escalate on source-vs-source fights (any stage)

Fires whenever two sources that each claim authority disagree on a checkable fact: spec vs backtest output, architecture note vs code, a prior verdict vs a live recompute, an agent's claim vs the artifact it cites. Symptom in the wild: the session degenerates into the user correcting agent hallucinations round after round, each "fix" contradicting the previous one — that oscillation IS the trigger. It means the fight was never adjudicated, only papered over.

Also fires on a **self-contradiction**: two statements in the same write-up (root cause, spec section, report) that cannot both hold. Before writing any root-cause or plan section, run a one-pass self-check — list the causal chain's claims and, for each pair, ask "can both be true at once?"; a "no" is a Motion, never a footnote.

**Term conflicts** are source-vs-source fights too: a spec section, plan row, diagram or code that contradicts the term row it traces to, or two rows that overlap or give one name two meanings. The confirmed table row is the authority; the other side is amended in the same session. If the row itself looks wrong, ask the user (`neuron-looper-core/references/term-pointers.md` §3, §5) — never edit a row silently.

Protocol, strictly in order:

1. **Freeze** — stop all work built on either side. The forbidden move is **harmonizing**: inventing an explanation that lets both sides be true without evidence. That is the hallucination the interrupt exists to kill; picking a side silently is the same crime.
2. **Name the center** — one line: `A per <source> vs B per <source>`, each side stamped with provenance: **live** (recomputed this session) / **stored** (artifact on disk, may predate features) / **derived** (someone's summary of something else). This line is the Motion draft.
3. **Provenance check first** — the cheapest court is no court. Version skew, a stale artifact, a backtest run against the wrong config, or a spec sentence nobody updated settles most fights (see the Stage-1 incident: stored artifact vs live recompute). If one side proves non-live and the live recompute agrees with the other, close here and jump to step 5.
4. **Self-convene for evidence, user adjudicates** — otherwise post a one-line notice (`[CONTRADICTION] <Motion> — convening Verification court`) and convene immediately under the Verification court rules to gather evidence; no authorization wait is needed for that evidence gathering. The ruling itself goes to the user in either gear (【自动档】 lists the Contradiction Interrupt among its stop-and-ask bullets, `references/gear-mode.md`); the court recommends, it does not decide for the user. Gate-1 confirmation still governs the initial convene ruling. Neither source outranks the other by type — live evidence and confirmed intent decide their respective facts.
5. **Amend the loser** — the ruling must name which artifact was wrong, and that artifact gets corrected in the same session: spec line rewritten, backtest re-run with the right config, note updated. Downstream work built on the losing side is invalidated and redone, never patched around. An unamended loser re-fires the same contradiction next session.

If the fight surfaces after handoff (inside the engineering loop), the loop pauses, this interrupt runs to a ruling, then engineering resumes on the corrected spec — one ruling beats ten rounds of correcting agents.
