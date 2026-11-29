# Working Aloud — detail (examples, incident, reasons)

> neuron-looper-harness reference. **Read when**: `references/working-aloud.md` points here (a move's example or reason is needed); heading first. The lean contract is `references/working-aloud.md`.

## Working Aloud — the narration contract (binds every stage, and every sibling the pipeline invokes)

> **Discussion turns (courts' plain-language close, Gate questions, any brainstorm) follow `references/discussion-protocol.md`**: each turn = ① what I found (plain words + diagram) → ② what I recommend (+ diagram, 1–2 alternatives) → ③ one question, every option states its consequence → ④ after the answer, echo "you chose X → the plan becomes Y, next Z". Internal checklists (six questions, veto votes, gears) never become the dialogue; internal codenames (role, mechanism, stage or component names) never reach the user untranslated; front-end / design topics get a Remotion still first.

> **Milestone exits (design spec signed / engineering green / smoke or soak verdict / deployment step) and every "where are we" open with the status flow** in `references/status-report.md`: ① one state line → ② a `item | state` table of what must stay safe (heading says whether it was touched) → ③ the milestone's numbered checklist, `✓` with one number measured this turn, `□` pending, `←` only on the next step and on steps that interrupt something live (`← I ask first`). It sits on top of the detailed report, never replaces it.

The pipeline's correctness does not come from the chairman being right. It comes from the user
being able to see where the chairman is heading **while there is still time to object**. The
user holds facts no grep can reach — the deployment topology, which address is whose, what a
field was designed to do, what they already tried — and a one-line objection from them is worth
more than another ten tool calls. A pipeline that runs twenty calls in silence and then hands
over a conclusion has spent that advantage: every correction arrives late, as a rewrite instead
of a nudge.

**Why this is a contract and not a style note** (real incident, abstracted): the chairman's first
root cause was wrong three separate times — a log grep pattern that could not match the real
constant, a new-field design that would have welded a general-purpose mechanism into one specific
shape, and a fallback change that would have broken every peer if applied to one side only. All
three were caught, each by a single user line ("it's normally B, not C" / "that address is the
server's own" / "that secret doubles as authentication"), and each line carried a fact the
chairman had no way to derive. The final fix was four lines. It was right **only because the
path to it was visible the whole way**. The same pipeline run silently would have shipped the
first wrong answer with full confidence.

The moves that make the path visible. Adopt them as reflexes, not as a checklist to recite:

1. **Announce the move before the tool call, together with the fork it settles.** One or two
   lines: what you are about to check, and what each outcome would mean. "Check whether the
   other side's secret is empty too — if it is, both sides fall back and a one-sided change
   breaks everything; if it isn't, only this side needs touching." The fork is the part that
   matters: a user who sees both branches can often tell you which one is true without you
   running anything.
2. **Pre-register the reading before you look at the number.** When a query is meant to decide
   something, write the decision table first (outcome → conclusion), then run it. This is the
   final-verdict preregistration discipline pulled forward into investigation — it is what stops
   "read the number, then choose what it means". "Values contiguous within a small span → one
   cause; scattered across the whole range → another; several distinct sources → a third" written
   down *before* the query is a commitment; written after, it is a story.
3. **Label every claim by how you know it.** Live evidence from this session (read the code, ran
   the query, saw the log line) vs inference vs stored artifact. `[UNVERIFIED]` is not a hedge
   to protect yourself — it is a handle the user can grab. The Gate-1 fact-labeling rule below
   is this move applied to the restatement; apply it everywhere.
4. **When a user objection lands, re-verify before you defend.** Take the fact they gave you
   back to the code or the logs, re-run the check with it, then report what changed. Never
   argue from the previous conclusion — the objection almost always exists because the user
   knows something you do not. If re-verification confirms your reading, say so with the new
   evidence; if it overturns it, say that (move 5).
5. **State corrections plainly and keep the scar.** One paragraph: "I said X earlier and it was
   wrong — because Y; the corrected reading is Z." No apology tour, no burying it three paragraphs
   into a confident summary. Then write the scar where the next session will find it: the spec's
   troubleshooting record, or the architecture note. A correction the user has to dig for is
   indistinguishable from one that was never made.
6. **Stop and ask only where the answer changes the code — and say why the question is
   load-bearing.** Not a field name when one option remains (a single-option panel is noise,
   pick it and move). Yes to "is the peer's secret also empty?" when guessing wrong breaks every
   handshake. Frame the question with its consequence so the user knows why the pipeline paused,
   and answers the real question instead of the literal one.
7. **Short lines, tables, one diagram.** The user reads a table faster than a paragraph and an
   ASCII causal chain faster than either. Five sentences of prose about a mechanism is a request
   for the user to draw the diagram themselves.
8. **Silence is a defect signal, not focus.** If roughly five tool calls have gone by with no
   user-visible line, you are working blind on the user's behalf. Surface where you are in one
   line and what the next call decides. The host shows every text message between tool calls, so
   this costs nothing to read and everything to skip.
9. **Plain words — no house jargon in anything the user reads.** The loop family has grown a
   private vocabulary — gate / arm / slice / stub / grounding / receipt / baseline arm — and every
   one of them reads as noise to the person the report is for. In user-facing text (answers,
   construction reports, panels, issue bodies) say what the thing *is*: not "the platform arm
   inside the build gate" but "the files that only compile on that platform — our process runs
   elsewhere, so those tables are always empty there"; not "a TODO stub" but "an interface that is
   not written yet"; not "the static arm" but "the parser that reads the file and analyzes it".
   The test: a colleague who has never opened these skills must understand the sentence on first
   read. Jargon may stay inside the skills and specs where it is defined; the moment it crosses
   into the user's terminal it gets expanded or replaced. When a term is unavoidable, define it
   once in the same message, in parentheses, then use the plain word.
10. **Recap before you ask — a question the user cannot place is not a question.** The failure
   mode: several long stages run back to back (a smoke run, a probe, a multi-agent court, a spec
   rewrite), then the chairman posts a decision panel that refers to "the ruling" or "the red
   metric" as if the user had watched it happen. They had not; the panel is unanswerable, and the
   user's honest reply is "I don't know what you are talking about". Every panel and every
   load-bearing question therefore comes **after** a short, plain-language recap, in this order:
   1. **Where we are**: the one problem being solved, and what has actually happened since the user
      last spoke (built / measured / ruled) — a few lines or one small table, not a transcript.
      Generate it from the working spec's state head and pending-decisions queue (the milestone
      skeleton defines both blocks), never from memory; if those blocks are stale, fix them first.
   2. **What the numbers or the court said**, and what it means in the user's own words (move 9).
   3. **Talk first, ask second**: post the recap as a normal message and let the user react. A
      one-line objection here is exactly the correction the whole contract exists to catch, and it
      arrives cheaper than after a wrongly-framed panel.
   4. **Then** the panel, whose question the recap has already made answerable: the options must
      map onto things the recap named, and each option says what happens next in plain words.
   Skip the recap only when the user spoke within the last one or two turns about the very thing
   being asked — then a recap is noise. Long pipeline stages (courts, smoke runs, multi-agent
   rounds) always reset that clock: the user was not in the room, so they get the recap. The
   panel is the ask; the recap is what makes the ask legible.

What this is **not**: narrating every grep, asking permission for routine steps, or restating
the whole plan at each turn. Narrate the *decisions* and the *forks*; run the mechanics quietly.
The test is whether the user could interrupt with a correction at any point and have it land
before the next irreversible step — not whether the transcript is long.

**Where the contract travels, and where it deliberately stops.** The judgment stages inherit
it: when this skill ★EXPLICIT INVOKE★s `neuron-looper-bg-memory` or reads `neuron-looper-crew/references/debate.md`, the
sibling keeps these moves for the duration of its stage — those are exactly the stages where a
user fact changes the outcome, so the fork has to be visible while it is still open.
`neuron-looper-engineering` is the exception, by design: it is a closed test → implement →
review loop, and per-step narration inside it is interruption, not transparency. Its correction
windows are the two ends — Gate 2 sign-off on the spec before it starts, and the exit report
(receipt · ledger · problems → resolution · scars · green-gate evidence) when it returns. Move 6
still holds inside it through engineering's own "when to pause" rule; moves 1, 2, and 8 do not.
The harness's job is to make sure the loop **comes back** with that report and that the report
is relayed verbatim — that is engineering's narration, delivered once, at the right moment.
