# Elicitation toolkit

> **Read when**: Phase 1 dig or Phase 3 self-critique.


Tools for Phase 1 (dig) and Phase 3 (self-critique). Each says **when to use it**. Pick
the one that unlocks the current block; never run them all. Examples are in English;
what you say to the user follows the user's current language.

## Contents
1. Peel the onion — said / wanted / real problem
2. The job sentence
3. Workaround teardown
4. Frequency × pain
5. Success scene + guardrail
6. Cost of not doing it
7. Halve — three cutting questions
8. Pre-mortem
9. Traps

---

## 1. Peel the onion

**When**: the user opens with a solution ("add an export button").

```
said          "add an Export-to-Excel button"
  │ why export?
  ▼
wanted        "every Friday I review this week's fills"
  │ what do you look at in the review?
  ▼
real problem  "which trades lost the most, and why"
  → maybe no Excel at all; what's needed is "this week's worst 5 + the reason"
```

Keep asking "why" until the answer is a **scene**, not a **feature**.

## 2. The job sentence

**When**: the need is scattered, or several needs are tangled together.

> 当 **[situation]** 时, 我想 **[action]**, 以便 **[outcome]**。  (the card's template — when / I want / so that)

- Good: "When an alert wakes me at night, I want to tell on my phone within 10 s whether it is real, so that I can decide whether to get up."
- Bad: "I want an alert page." — no situation, no outcome.

Can't be written → not clear yet. Two different sentences → two needs; rank them separately.

## 3. Workaround teardown

**When**: judging whether anything new is worth making.

The user always copes *somehow* today — typing commands, grepping logs, three terminals,
asking someone, ignoring it. Break the workaround into steps and find the worst one:

| Step | How it's done today | Time | Pain |
|---|---|---|---|
| 1 | ssh into the server | 10s | low |
| 2 | grep logs for the error | 2min | **high: can't remember the keyword** |
| 3 | read code to judge the cause | 5min | medium |

A new idea only has to be much better at **the worst step**. Replacing the whole chain is
usually overreach — and a strong "Halve" direction.

## 4. Frequency × pain

**When**: many wishes, need to rank or cut.

```
                 high pain
                     │
   rare but fatal    │  daily and painful
   → a safety net    │  → most worth exploring
 ────────────────────┼──────────────────── high frequency
   rare and harmless │  daily but mild
   → suggest not     │  → a small convenience
                     │
                 low pain
```

## 5. Success scene + guardrail

**When**: filling the card's 【成功画面】 line.

- **Main**: the thing that gets better, countable where possible (times, seconds, steps, ratio).
- **Guardrail**: the thing that must not get worse while chasing the main one.

| Need | Main | Guardrail |
|---|---|---|
| Alerts | "is it real?" judged in < 10 s | missed alerts don't increase |
| Bulk action | 50 items in < 5 clicks | mistakes are undoable |
| Console home | key status visible in < 1 s | backend request rate doesn't double |

"Users are happy", "better experience" are not measures. Prefer units the system
already has; the project lens, when present, lists them.

## 6. Cost of not doing it

**When**: any "is it worth it" moment.

Ask for the loss **before** the benefit. An uncounted cost of inaction defaults to zero,
which is exactly why worthwhile things never get done. Shape it so brainstorm can drop it
straight into the 💸 ledger row (topic / symptom / loss per week or month in a countable unit /
first-recorded date).

## 7. Halve — three cutting questions

**When**: building the "Halve" direction, or the idea feels bloated.

For each part of the idea:
1. Remove it — can the job sentence still be fulfilled? Yes → cut.
2. Does it serve the core user in the core moment, or "someone, someday"? The latter → cut.
3. Does it add a choice to the main path? Yes → at least demote it.

## 8. Pre-mortem

**When**: Phase 3 self-critique.

Assume that three months from now **nobody uses it**. Name the 3 most likely reasons:
- The entry is buried; the user forgets it exists
- The data is off; after two uses nobody trusts it
- Too slow; reading the log directly is faster

Which of these does the recommended direction already dodge? The rest go into 【存疑】.

## 9. Traps

| Trap | Tell-tale sign | Way out |
|---|---|---|
| Solution first | The wish names a widget ("a dropdown", "a popup") | Peel the onion back to a scene |
| Phantom user | "Users will feel…" with no one in mind | Ask for one person in one moment |
| Average user | Designing for "most people", pleasing nobody | Pick the core moment; others yield |
| Future-proofing | "We might need X later" | Later is later; every reservation is upkeep |
| Only a main measure | No guardrail | Add one thing that must not get worse |
