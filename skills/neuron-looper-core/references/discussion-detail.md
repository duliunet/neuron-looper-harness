# Discussion lane

> Full text behind core `references/discussion.md` (condensed entry). Read only the section a row or the condensed file names — heading first, never the whole file by default.  **Read when**: the lane switch rules "discussion"
> The core router (`neuron-looper-core/SKILL.md`) holds the one-line form of every rule here; this file holds the procedure, templates and the reasons. Never restate a rule from here in the router at full length.

## Stage steps covered by this file

The binding step chain lives in `references/discussion.md`; this file holds only the procedures, templates and reasons below.

### Entry mode switch — discussion lane vs construction lane

Every invocation shares Stage 0 → 0b → Gate -1, then **rules which lane it is in
before anything else happens**. The two lanes exist because "should we do this"
and "do it" need different sibling skills, and a loop that blurs them either
writes code during a brainstorm or brainstorms in prose while pretending to build.

| Signal | Lane |
|---|---|
| Working spec header status is "讨论中" (discussing); or no working spec exists yet; or the user's wording is exploratory ("I'd like to / should we / is it worth / options / discuss / brainstorm / what if") | **Discussion lane** |
| Working spec header status is "施工中" (building) **and** it carries a 【current workable item】; or the user's wording is imperative ("go / continue / do / implement / run"); or a bare invocation with such a spec present | **Construction lane** |
| Signals conflict (e.g. the user says "go" but the spec is still `讨论中` with no workable item), or neither matches | **One question panel (discipline 7)** — two options: discuss / build. Never guess |

**Discussion lane** — Gate 0 is executed by ★EXPLICIT INVOKE★ of the
`<domain brainstorm skill>` (`<prefix>-brainstorm`, a sibling of the milestone):
its six-question veto trial and veto table are the Gate-0 procedure, never
re-enacted from memory in prose. **If the project has no `<prefix>-brainstorm`
yet, ★EXPLICIT INVOKE★ `skill-creator` to generate it first** — built on the
dialogue discipline of `superpowers:brainstorming` (one question at a time,
explore intent before solutions) with its §1 pointing at the shared turn protocol
`neuron-looper-harness/references/discussion-protocol.md` instead of restating it,
plus the six veto questions and an empty
"idea → veto reason" table for the project's own case law to grow into. The
lane's only deliverable is the working spec: hypothesis, falsification criteria,
【current workable item】, and dated veto records for ideas that died. Status
stays "讨论中". **No code is written in this lane — not a prototype, not a
probe patch.** **Talking to the user in this lane follows
`neuron-looper-harness/references/discussion-protocol.md`** (v25): each turn =
① what I found (plain words + diagram) → ② what I recommend (+ diagram, 1–2
alternatives) → ③ one question whose options state consequences → ④ echo what
the answer changed; veto questions / ledger / gears stay internal and in the spec,
house jargon never reaches the user, front-end or design topics get a Remotion
still first. It ends with a question panel: start building / keep discussing
/ shelve. "Start building" flips the spec status to "施工中" and enters the
construction lane in the same session.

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

**Diagnosis cap (v38)**: seven rounds on the same blocker without a decisive result → stop at the end of round seven, write a blocker card (symptom · excluded · evidence · fork · 2–3 options with cost and recommendation) into `⏳`, and ask the user; never start round eight. A round = one hypothesis + one measurement + one conclusion; re-testing with different parameters is a new round. A root-cause pivot (the claimed mechanism or fix layer changes) counts as a round; the 3rd pivot on the same symptom forces the blocker card at once. An unreproduced root cause or a 2nd pivot makes the next slice a discriminating control-group experiment (`neuron-looper-testify/references/discriminating-experiment.md`). Full text: `references/disciplines.md` of the milestone.

**Status flow at every exit** (design / build / test / deployment, and whenever the user asks "where are we"): open the report with `neuron-looper-harness/references/status-report.md` — state line → table of what stayed untouched → the milestone's numbered checklist (`✓` with one number measured this turn, `□` pending, `←` on the next step and on anything that interrupts something live). The detailed report follows it. Block ④ is the 3-level workspace git sweep (`neuron-looper-harness/references/git-report.md`): scan root · depth · branch · HEAD · uncommitted · unpushed; all clean still reports the repository count.

Once the build gate holds, deliver the development architecture diagram (mermaid, user-language nodes, one node per plan row) and the development plan (▶ 开发计划: one row per functional module, ☐ / ◐ / ☑ / ⚠, evidence on ☑) into the spec head BEFORE offering "start building" (v33).

**Wording (v34)**: every spec section the discussion lane writes — goals, design, plan, veto records — uses neutral engineering vocabulary from the first line, and is scanned before the handoff panel (`neuron-looper-harness/references/wording.md`). The spec is what later sessions read back and quote; filter-prone words in it block those sessions.

