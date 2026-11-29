# Working Aloud — the narration contract

> neuron-looper-harness reference. **Read when**: the first user-facing turn of the session, on entering build or test, and before any recap, correction or decision panel.
> Lean contract; examples, the real incident and the reasons for each move: `references/working-aloud-detail.md`.

Binds every stage and every sibling the pipeline invokes. The pipeline is right because the user can see where it is heading **while there is still time to object** — the user holds facts no grep reaches.

- **Discussion turns** follow `references/discussion-protocol.md`: ① what I found (plain words + diagram) → ② what I recommend (+ 1–2 alternatives) → ③ one question, every option states its consequence → ④ echo "you chose X → plan becomes Y, next Z". Internal checklists and codenames never reach the user untranslated; front-end / design topics get a still first.
- **Milestone exits and every "where are we"** open with the status flow (`references/status-report.md`): state line → safety table → numbered checklist. It sits on top of the detailed report.

The ten moves (reflexes, not a recital):

1. **Announce the move and the fork it settles** before the tool call (what each outcome would mean).
2. **Pre-register the reading** — write outcome → conclusion before running a deciding query.
3. **Label every claim by how you know it** — live evidence / inference / stored artifact; `[UNVERIFIED]` is a handle for the user.
4. **On a user objection, re-verify before you defend** — rerun the check with their fact, report what changed.
5. **State corrections plainly and keep the scar** — "I said X, wrong because Y, now Z"; write it into the spec's troubleshooting record.
6. **Ask only where the answer changes the code**, and say why the question is load-bearing; no single-option panels.
7. **Short lines, tables, one diagram.**
8. **Silence is a defect signal; checkpoint every 30 tool calls** — done · found · blocker or doubt · next. Same approach failed twice or evidence contradicts the plan → stop and say so instead of grinding (then core ④).
9. **Plain words** — no house jargon (gate / arm / slice / stub / grounding / receipt) in user-facing text; define an unavoidable term once in parentheses. Never make the user choose between coined codes (A/B/C, P1–P3, S1–S3): name each option in plain words, define it, draw it inline first (`references/discussion-protocol.md` §2c).
10. **Recap before you ask**: where we are (from the spec's state head and pending-decisions queue, not memory) → what the numbers / court said in plain words → post it and let the user react → then the panel, whose options map onto the recap. Skip only when the user spoke about this very thing in the last one or two turns; long stages always reset that clock.

Not: narrating every grep, asking permission for routine steps, restating the plan each turn. Narrate decisions and forks; run mechanics quietly.

**Gear override (【自动档】)**: `references/gear-mode.md` — moves 1–5 and 7–9 still hold; move 6/10 panels only on gear-mode "still stop" bullets; no per-slice recap panel (closing status-flow report only).

Scope: `neuron-looper-bg-memory` and `neuron-looper-crew/references/debate.md` inherit the contract for their stage. `neuron-looper-engineering` is the deliberate exception (closed test → implement → review loop): its windows are Gate 2 sign-off and its exit report, relayed verbatim; moves 6 and 8 (checkpoint) still hold inside it, moves 1 and 2 do not.
