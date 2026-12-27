# Brainstorm — goals, checklist, start gate, development plan

> Generic method; artifact headings stay in the spec's language (the templates below are the family's existing spec headings).

## Three layers

| Layer | Meaning |
|---|---|
| Short | next startable milestone, done in 1–2 slices |
| Mid | what this spec looks like at close |
| Long | cross-spec product direction |

## Design checklist (one per layer, 10 items × 10 %)

| # | Item | Check criterion (observable) |
|---|---|---|
| 1 | Goal sentence | "When ___, I want ___, so that ___", user-confirmed |
| 2 | Acceptance number | at least one native-unit criterion |
| 3 | Option chosen ★ | comparison shown, user picked (a `★` decision row) |
| 4 | Landing site ★ | files + symbols named; framework touches passed discipline 0 |
| 5 | Pending cleared ★ | every ⏳ row on this goal answered or marked non-blocking |
| 6 | Premises verified | dependencies / platform paths / interfaces measured or read this round, with evidence |
| 7 | Boundaries and counter-example | what is not done + ≥ 1 counter-example |
| 8 | Blast radius | consumers grepped; mixed-version cost written |
| 9 | Slicing | first slice fits a ≤ 1000-char mini spec (goal · criteria · regression set · out of scope) |
| 10 | Cost of not changing | a 💸 ledger row for this goal |

Progress table (spec head, refreshed at every discussion exit; status head gets `目标进度 | 短期 x% · 中期 y% · 长期 z%`):

```markdown
## ▶ 目标与进度
| 层 | 目标 | 进度 | 未勾项 (下一问围绕它) |
|---|---|---|---|
| 短期 | ... | 70% | 4 落地位置 ★ / 5 待决清零 ★ / 9 切片划分 |
```

Ask rule: each round, the smallest unchecked short-term item (discussion protocol ①②③④); mid-term after short-term is complete. Answer → check → refresh → write spec.

## Start gate

"开干" (panel, text or status-head "next step") only when: all three goals written and confirmed (item 1); short ≥ 90 %; all three ★ short-term items checked. Otherwise the panel offers only 继续讨论 (下一问: 第 N 项) / 搁置, preceded by "短期目标 x%, 还差: …".

| Excuse | Reality |
|---|---|
| "Only one small item left, ask about starting" | the gate reads the table, not a feeling; the missing item is the next question |
| "The user said they want it" | wanting = a long-term goal, not a complete short-term design |
| "Start now, design during construction" | construction Gate 0' does not design; it sends you back |
| "Writing 'next: start' in the status head is not asking" | the next session will act on it — it counts |

## Start delivery: architecture diagram + development plan

1. One mermaid diagram: new/changed modules, call relations, interface points; each node labelled with goal layer and plan number.
2. Development plan, one module per row:

```markdown
## ▶ Development plan (start-of-work delivery, progress 0 / N)
| # | Feature module | File + symbol | Goal | Slice | Status | Evidence (commit · criterion numbers) | Basis terms |
|---|---|---|---|---|---|---|---|
| 1 | ... | | short-term | P0 | ☐ | | <term name or ID, at least one> |
```

- The heading and column names above are the canonical English forms; write them in the user's language, and when reading accept the aliases in `neuron-looper-core/references/language.md` (e.g. `## ▶ 开发计划`, `功能模块`, `依据术语`).
- States: ☐ todo / ◐ doing (≤ 1 row) / ☑ done (evidence required) / ⚠ blocked (reason required).
- Diagram nodes and plan rows map one-to-one.
- The user then picks 开干 / 继续讨论 / 搁置; a missing module or unreadable diagram = keep discussing.

## Round order and replanning (multi-round campaign)

- When discussion lays out a multi-round order, enable `Multi-round campaign: on` in the state head (`Campaign summary` row), fix the initial acceptance-item IDs (`A1..Ak`) and denominator, and write the `R0` discussion row into `## ▶ Round ledger` (`neuron-looper-harness/references/round-convergence.md` §§1–3).
- Later departures from that order append a non-counting `replan` event row (`R<n>·replan`) recording the reason, postponed items, and where each goes; postponed items stay open until done, deferred, or canceled by the user.

## Spec exhausted: next goal

"Spec exhausted" is derived only after formal `close` succeeds (`neuron-looper-harness/references/round-convergence.md` §6). The exit lists verified meaningful candidates with a "Do not start now" option, never writes a new open `⏳` row back into the closed spec, and starts the new brainstorm (three-layer goals + `R0` order) only after the user answers.

## Wording check

Every spec section uses neutral engineering vocabulary from its first line; scan before the handoff panel and fix to zero hits (`neuron-looper-harness/references/wording.md`).
