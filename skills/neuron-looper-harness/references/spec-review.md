# Spec review — independent review of a spec before construction

> Harness reference. **Read when**: a spec is about to offer "start building" (core `references/discussion.md` HANDOFF · brainstorm §2b) · a spec review reply comes back · a delta round is due. Code review stays in `neuron-looper-engineering/references/review-brief.md`.

## 1. When, and the ask-first round

- Each working spec is reviewed once, at the discussion HANDOFF before the first "start building" — not once per construction slice. Out of scope: a spec whose planned slices are all `change_tier: tweak` (work-kinds §2b.1), and wording / config-only specs; they carry `spec-review: n/a — <reason>`.
- Same ask-first round as code review: assume the spec has bugs, list the likely weak spots, ask once (directions · `skip review` · typed answer).
- `skip review` is offered only for an ordinary spec. A spec that touches a core back-end algorithm (`review-brief.md` § Fresh-session final review) or changes / removes a live mechanism (core `references/disciplines.md` § Live-mechanism change sheet) cannot skip. Unsure → treat it as unskippable.
- A skip is recorded in the state head: `spec-review: skipped (user) — <coordinate of the answer>`.

## 2. Reviewer

- A fresh independent session that never saw the authoring work. Prefer a model from another vendor when the host offers one; otherwise a fresh session of the same model, recorded as `same-model`. Round 2 is a fresh session too, never a resumed one.
- The reviewer gets no tools: everything it judges is pasted into the prompt — the spec section (state head, `goal-card`, `gate1`), the diagnosis report, line-numbered code excerpts of every landing site, red lines, standing user decisions and principles, plus a concise architecture diagram (ASCII, ≤ one screen: components + data / control flow of the touched area, landing sites marked) and a concise genome table (term ID → name → one-line meaning → where defined; only terms the material uses). Neither exists in the project → author a minimal one for the review; never skip it.
- Prompt and reply are saved as evidence under `runs/<prefix>/` (`references/workspace-layout.md`), never pasted into chat. No helper script runs → write the prompt file by hand and pass it as the subagent brief.

## 3. Round 1 brief (full; fill, never narrow)

```
No tools, no file reads. Review only the material pasted below. Answer in <user language>.
Material: ① spec <section> (pending review, not live) ② diagnosis report ③ code excerpts with line numbers
          ④ architecture diagram ⑤ genome table.
Red lines · standing decisions · user principles: <list>
First an overall verdict (pass / pass with reservations / fail), then findings, each tagged 必改 / 应修 / 建议,
each written as problem → reason (quote the spec or a number) → concrete fix.
Must answer: Q1 … Q3 <named questions from the spec's open items>.
Also check, where they apply: information leakage / look-ahead (data not available at decision time) · degenerate or runaway
solutions the objective allows · definition consistency (one name, one meaning across spec, report, code) ·
done criteria executable and observable · handling of locked rules and earlier decisions · slice bounds
(≤1 new mechanism; switched off = identical to baseline) · <domain lens from the instance>.
Write the full review, not an outline.
```

## 4. Verdict table — main thread, written into the spec

| # | level | finding (plain words) | verified at (`file:line` / number) | adopt / reject | reason | fix |
|---|---|---|---|---|---|---|

- Verify every finding against code or data before ruling; nothing is adopted or rejected on the reviewer's word alone.
- **Reverse check**: the proposal and every fix are checked against standing decisions and user principles; a conflict becomes a `⏳` question, never a silent adoption.
- **No new constants**: a fix that adds a new constant or threshold is replaced by a version built from existing definitions; only when none exists does the constant go to the user as a question.
- Ask the user before acting on findings (harness iron rule): the table in plain words, one recommendation per finding.

## 5. Round 2 — delta only, then stop

- Brief: the round-1 verdict and its 必改 summary · what was adopted / rejected and why · the user's new decisions · then only the changed sections. "Review only these changes."
- At most **two reviewer rounds** per spec (full, then delta). Items still open after round 2 go to the user as `⏳` questions (≤3 per card, `references/discussion-protocol.md` §2); no third reviewer round unless the user explicitly orders one.
- The count is per spec, not per version: a rewrite after the user's ruling does not reset it. A user-ordered extra round is delta-only and recorded as `r3 (user-ordered) — <coordinate>`.
- Build gate item: `spec-review:` at a §6 terminal value.

## 6. Record

State head line: `spec-review: r<n> · <reviewer> <model> · 必改 n / 应修 n / 建议 n · <status>`; the line ends with its status: `open n` while open, and at the end exactly one terminal value the build gate accepts — `open 0` · `skipped (user) — <coordinate>` · `ruled (user) — <coordinate>` (the last two replace `open n`). Two rounds held → the optional report page (`references/status-report.md` §4).
