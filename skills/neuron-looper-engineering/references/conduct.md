# neuron-looper-engineering — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

## Engineering principles (one-line form; full text in `references/principles.md`)

Tiebreaker: **a working product beats elegance, and simplicity beats speculation.** Before IMPLEMENT, say which principles shaped the round; name any principle you will violate and why.

1. Architecture first, implementation restrained — no speculative abstraction; abstract at the second real use case; no `TODO: fix later` as a plan.
2. Elegant modules — high cohesion, small stable interfaces, files under the project ceiling (default 500 lines); **one executor per operation**: batch/multi-open and single-shot entries share it (single = the one-step case), never two implementations.
3. Clear boundaries — models do not leak across layers; validate at the boundary; no cross-layer mutable state.
4. Security and isolation by default — every external input untrusted; no process-wide "current X"; secrets never in code, logs or responses.
5. Concurrency and failure designed up front — idempotency, races, timeouts, cancellation, release; no unbounded retry or swallowed error; every acquisition is released on all exit paths (quiesce, then measure), and a bounded queue declares its overflow policy.
6. Complete frontend states — loading / empty (says why) / error / retry / feedback / accessibility; stale responses never overwrite fresh ones.
7. Reuse before adding — check existing deps and framework helpers (lifecycle wrappers, buffer pooling, concurrent maps) with evidence; settled at Stage 2.
8. Preserve context — every non-obvious decision, workaround or debt records reason, blast radius, risk, removal condition.
9. Verifiable, observable, reversible — thin vertical slice first; every intermediate commit shippable; every new mechanism has a tested fallback to the old semantics.
10. Deletion over compatibility — internal paths are deleted outright; external-contract compatibility is stated explicitly before any shim.

## Output hygiene (construction turns)

Long chat output about low-level system internals gets the reply blocked and forces a model downgrade; the work itself never needs it in chat.

- **Code lives in files, not in chat** — write it with Edit / Write; never echo a file body, a diff or a long snippet into a message. Report as `file + symbol → what changed → test result`.
- **System internals stay at component level** — OS / device / process / input / privilege interfaces are named by the project's own symbol and one-line purpose, in neutral engineering vocabulary; no step-by-step prose walkthrough of how the platform works underneath.
- **Read quietly, summarize short** — after a long read, at most 5 plain lines of what was learned, then act; never merge a long reading recap and the next action into one message.
- **Wording check** — before: spec, comments, log strings and commit messages use neutral engineering vocabulary (platform-internals family first); after: Stage 3 review dimension **wording** on this round's diff and the Stage 4 scan on the slice diff + spec, file + count only, rewritten to zero (exempt: external API identifiers, import paths, OS symbol names). Single source: `neuron-looper-harness/references/wording.md`.
- **Blocked once → shrink, do not retry** — never resend the same text; move the detail into the file or the spec, send the 3-line form, continue the loop on the same model.

## When to pause and ask

Autonomous is the default. Stop only when continuing means guessing: the goal has genuinely different readings (list them); no governing skill and the from-scratch design forks; the same test red after 3 distinct fixes; an external fact changes the design, scope or feasibility (research policy: `neuron-looper-harness/references/web-research.md`); a decision that is the user's (data loss, unexpected dependency, architectural fork). Give a compact status (green / red / tried / the question) and wait. **Seven-round cap (v38)**: when the same blocker survives seven diagnosis / test rounds without a decisive result, stop at the end of round seven, write the blocker card (symptom · excluded · evidence · fork · options) and ask; never start round eight. **Before the 4th fix** (i.e. at that pause): if the red is stable and the code looks correct, run the reference comparison in `neuron-looper-harness/references/breakthrough.md` — a wrong judging format reproduces the same red forever, and more patches only add surface area. **Root-cause discipline (v67/v68)**: an unreproduced cause is written `hypothesis · confidence` and the next slice is repro-first; a root-cause pivot counts as a diagnosis round and the 3rd pivot forces the blocker card; an unreproduced cause or the 2nd pivot triggers the discriminating experiment (`neuron-looper-testify/references/discriminating-experiment.md` §5d) — rules in `neuron-looper-harness/SKILL.md` and `references/work-kinds.md` §2.

## Exit report (one-line form; full checklist in `references/report.md`)

In the user's current language, after push. When invoked from harness or a milestone it is the caller's Stage-3 construction report, posted before control returns and **opened with the status flow** (`neuron-looper-harness/references/status-report.md`). It carries: task + shipped · governing skills · green gate command + result · review clean (which pass) · change summary · self-verified cells with evidence (testify tiers) · **`engineering-testify-handoff`** (changed_symbols · T0/T1 + coords · routed_suites · uncovered · smoke_skipped — schema in harness `gate2-handoff-detail.md` § Producer) · **reuse table + new-code table** (what existing code was used, file:line; each new symbol: where it was searched for and why nothing fit — `report.md`) · commit + pushed · distill targets · **problems → root cause → resolution table** · workarounds and scars · **invocation receipt** (each companion skill ✓ / ✗). Once smoke / integration and build + deploy are green, it pastes the `status-report.md` §3 **slice-exit checklist verbatim** (code: with the review receipt). **Ends with status-flow block ⑤** (spec done % + one next focus) unless the slice continues to testify, where testify writes it. State completion without hedging; name any lingering doubt. **Invoked standalone** (no harness, no milestone): before the report, write the working spec's `▶ 结论记录` and set its state head to `已收口`, per `neuron-looper-harness/references/work-kinds.md` §3 — the record is what a later session recalls.
