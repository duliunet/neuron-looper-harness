# Discussion lane

> Procedures for `discussion.md`. Follow its stage order and the core SKILL.md stops. Fetch only the triggered section.

### Entry mode switch — discussion lane vs construction lane

Apply core SKILL.md routing even to bare or imperative entries. Never replay the six-question trial from memory. When generating a missing brainstorm sibling, use the dialogue discipline of `superpowers:brainstorming` (one question at a time, intent before solutions). Point §1 to `neuron-looper-harness/references/discussion-protocol.md`, include six veto questions and an empty idea/veto table. Write only the spec with dated vetoes, never a prototype or probe patch. Keep internal terms out of conversation. Show a Remotion still first for frontend/design. An approved start enters construction in the same session.

**PM opener (v22; broadened v46).** Before Gate 0, the discussion lane decides
whether this question needs the product pass. Run PM when either holds:

- **Fuzzy idea** — the user cannot state it as "when ___, I want ___, so that
  ___", says they can't put it into words / asks for inspiration, or offers a
  solution with no stated problem.
- **User-visible design question** — the answer adds or changes a surface the
  user sees (page · panel · card · control · layout · visual hierarchy), even
  when the need is already clear. PM produces 2–3 direction stills before Gate 0;
  an engineer's single sketch is not the product pass.

PM digs out the real need and its boundaries, diverges into 2–3 directions plus
a radical one (direction-level layer / cost / reversibility, one Remotion
prototype still of each direction's key moment in the product line's own
front-end style — remind the user to install Remotion when missing), and writes
a `🎯 需求确认单 (pm)` card into the working spec. Then Gate 0 ★EXPLICIT
INVOKE★s `<prefix>-brainstorm` on that card.

**Trivial exception.** A one-line factual question, a copy/text-only change, or
a question with no layout or visual choice is answered in plain text — no PM,
no still. Say "PM skipped: trivial" in one line. Never use this exception to
avoid the product pass on a real design question.

**Skip token**: the spec already carries a 🎯 card for this idea, or the idea
is already a situation + countable goal + boundary — say "PM skipped: <reason>"
in one line. PM never vetoes (that stays brainstorm's), never runs in the
construction lane, and writes no code. Why: a veto trial run on a fuzzy idea
judges the first concrete shape the conversation happened to produce, not the
need; a vetoed shape then reads as a vetoed need in the case law.


### Diagnose before build

**When**: Stage 1 rests on a causal claim ("X causes Y", "Z dominates the error") and the fix is costly to build or to undo. A wording / config-only spec (also outside spec review, `neuron-looper-harness/references/spec-review.md` §1) or an already-reproduced bug skips it. Either way the spec carries one line: `diagnose: confirmed | falsified | no verdict power | n/a — <reason>` (wording / config only: `diagnose: n/a — wording/config only`).

1. Write the falsification criteria and each arm's predicted outcome into the spec before running anything.
2. Existing data and read-only scratch scripts only; no product-code edit; long runs follow the instance's ignition rule.
3. Baseline arm first: it must reproduce the recorded result bit-identically on `<domain equivalence metrics>` (same as the pure-refactor gear, `references/gates-detail.md`); a mismatch leaves every other arm without verdict power until explained.
4. Two or more competing hypotheses → `neuron-looper-testify/references/discriminating-experiment.md`.
5. Verdict back into the spec (confirmed / falsified / no verdict power) with evidence under `runs/<prefix>/`; a falsified claim returns to Stage 1, never into construction. Rounds count toward the diagnosis cap (`references/disciplines.md`).

### Cost-of-inaction ledger

The other half of the asymmetry: the cost of breaking something is recorded as
case law; the cost of *not* fixing a known problem is recorded nowhere, so it
weighs nothing. The working spec carries a fixed section:

```markdown
### 💸 不动的代价台账
| 议题 | 现象 | 可量化损失 (口径) | 首记日期 | 被否轮次 | 上次复审 | 状态 |
```

Three rules hang off it:

1. **Sixth question** appended to the veto trial: *what does not changing cost,
   and where is it recorded?* Unanswerable → record it in the ledger first; no
   veto is ruled on an unrecorded cost.
2. **Veto ballot format**: `risk of changing = X (live evidence this round: file
   + symbol, or this round's measurement) > cost of not changing = Y (ledger row
   N)`. A ballot that cites only historical vetoes and no live evidence is
   **invalid** — the ruling becomes "need premise" and goes to the harness
   Design court, where the YAGNI reviewer must answer against the same ledger
   row.
3. **Forced re-review**: a ledger row vetoed in ≥ 2 rounds, or open ≥ 30 days,
   MUST appear as an option on the next discussion-lane handoff panel. Silently
   skipping it is a skill failure; the panel is where the user decides to push,
   re-trial, or retire it.

Once the build gate holds, deliver the development architecture diagram (mermaid, user-language nodes, one node per plan row) and the development plan (▶ 开发计划: one row per functional module, ☐ / ◐ / ☑ / ⚠, evidence on ☑) into the spec head BEFORE offering "start building" (v33).

**Wording (v34)**: every spec section the discussion lane writes — goals, design, plan, veto records — uses neutral engineering vocabulary from the first line, and is scanned before the handoff panel (`neuron-looper-harness/references/wording.md`). The spec is what later sessions read back and quote; filter-prone words in it block those sessions.
