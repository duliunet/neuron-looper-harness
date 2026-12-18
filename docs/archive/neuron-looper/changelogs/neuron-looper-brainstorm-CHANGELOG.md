# Changelog

- 2026-12-18 Batch discussion reads by stage and share the session genome until compaction, a file change or a new or changed term.
- 2026-12-11 §1: a discussion-lane requirement that contradicts an existing genome row pauses and asks the user to choose between updating the genome row (§5 change discipline) and adjusting the requirement wording / scope; never resolved silently.

- 2026-12-08 v81 · SKILL writes `阶段: brainstorm` on entry, `spec` on go; a spec with a missing / unknown `阶段` restarts here; a `paradigm` slice leaves `brainstorm✓@<coordinate>`.
- 2026-12-04: `references/goals-and-plan.md`: spec-heading templates are the family's existing headings, not a Chinese standard; headings stay in the spec's language.

- 2026-12-04: §6 adds a hard rule — when one batch of brainstorm questions has been asked and the model judges that batch can be closed, deliver one openable alignment-report Page right away, in the user's preferred language or the language of the current discussion, without waiting for the user to say the discussion is finished, to start building, or to shelve it. Form only: one-sentence conclusion, figures, one table of settled definitions (number, definition, conclusion, status and decision time). Do not list the model's own extra reading as still to be aligned. Do not copy any project's model definitions into this generic rule.

- v78 (2026-12-02): §2b: the start gate also takes core HANDOFF's conditional items (spec review, diagnosis verdict, live-mechanism change sheet).
- 2026-11-29 synced from the public neuron-looper-harness repo (9444b83); its changes since v1.0:
  - Exit runs the harness close self-check before the git sweep.
- v77 review fix: draft template is engineering Stage 1 (goal · observable done-condition · layer · non-goals), not the construction slice spec; six questions are answered from the repo while drafting (a veto skips grilling); open decisions go to `⏳ 待你决定`; each done-condition names its verification method; term-pointer §7 splits `brainstorm panel` vs `brainstorm 开干`. (t463u)
- v77: draft-first for bounded and architecture paths — the entry row and `grill-protocol.md` say to write the ≤1000-char slice spec first (the core `build-detail.md` slice template, same as engineering Stage 1), mark open decisions `pending user confirmation` with a recommended default, name a verification method on each acceptance line, and grill only the open items. Start gate and six questions unchanged. (t463u)
- v77: output contract no longer lists term-pointer gate item numbers; it names the `term-pointers.md` §7 brainstorm-exit items and keeps the two moments (before any panel / before 开干). (t463u)
- v76: whenever an answer card / question widget (答题卡) is shown, mark the recommended option first with `（推荐）` and one plain-language sentence of reason; if none is recommendable, write `本次不做推荐，因为 …`. Grill protocol and the output contract match. (t659u).
- v75: human-facing text uses the plain term name only (never a bare ID); output contract `依据` lines use names; name cap default 8. (t655u).
- v74: entry reads `<prefix>.genome.md` (fallback `terms.md`) first, before the working spec; fatal rule ⑥ and the output contract point at the new file name. (t652u–t654u).
- v73: fatal rule ⑥ — the model never adds a term itself; terms are admitted only by asking the user (name · definition · parent · category); output contract adds the `依据：Txx` line and the grown / root gate items; section pointers follow the rewritten `term-pointers.md` (§7 gate).
- v72 #31: fatal rule ⑥ no coined terms; output contract opens with `术语与口径` (rows by ID from the milestone term table); term-pointer gate items 1–4 before any panel and item 5 before 开干; anti-pattern row for restated concepts. Rules live in `neuron-looper-core/references/term-pointers.md`.
- v72: Gate 0 receipt = the `<prefix>-brainstorm` instance coordinate only; the instance Reads this method (no second Skill invoke).
- v71: created — generic brainstorm method extracted from the family instances (English); instances keep only their domain lens.
