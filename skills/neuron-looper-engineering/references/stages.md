# neuron-looper-engineering — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

### `change_tier` from harness (work-kinds.md §2b.4)

When the calling harness / Gate 2 spec carries `change_tier:`:

- **`tweak`**: one tight round — unit/self-run green is enough to exit Stage 3; self-review only for a docs / trivial tweak (say so); a code / scripts / config tweak still closes on an independent review (one lightweight review subagent is enough); skip testify→domain-smoke ring before returning green; still leave a short review note; Stage 5 distill optional. Integration screenshot rule still wins if the slice is integration.
- **`slice`**: full Stage 3 as below (default when the field is missing).
- **`paradigm`**: full Stage 3 + independent review; do not self-review.

## The five stages (one-line form)

```
1. SPEC        ≤1000 chars, user's language: goal · observable done-condition · layer (substrate vs business) · non-goals.
               Neutral vocabulary from the first line (wording check, before).
               Terms by name or ID (the spec is agent-to-agent; words to the user use the name plus a short explanation), from the spec's Terms & Definitions section (aligned with <prefix>-looper-milestone/references/<prefix>.genome.md, fallback terms.md). Before writing this slice spec (Stage 1) and before each code edit (Stage 3), write two lines in the spec: `long-term: bound by <row name> — <invariant>` · `short-term: this slice changes <delta>, kept by <how>`;
               the term-pointer gate items that neuron-looper-core/references/term-pointers.md §7 assigns to engineering Stage 1 — plan rows carry a `依据术语` column — FAIL → back to the milestone and ask the user, no code.
               Do not pause for approval. ONE slice only: >~3 items / >1 module / not provable by one smoke recipe → split, spec the first.
2. REFERENCE   pick governing skills — the project's framework skills (substrate, always when touched) + <prefix>-* (discovered by name);
               settle reuse / dependencies here (principle 7); one routing line in the spec.
3. CORE LOOP   ★testify (tier + card, for developer self-verify too) → TEST (unit + self-run, read real output; each in-scope term row's check test written first; real-chain smoke = Gate 2: ★<prefix>-*-test) → IMPLEMENT (both skill layers; **surgical by default** + **prefer framework reuse**; house dialect;
               a defined concept's code carries `see Txx`)
               → CODE-REVIEW via an **independent reviewer** by default (docs/trivial may self-review and must say so), "last look ever" mindset, every dimension ticked or "none" said; after the review report ask the user before acting on any finding
               (backend elegance + performance; frontend mobile adaptation when the diff touches UI — long text, card overflow, touch targets),
               every finding fixed / knowingly-not-fixed with a written reason / logged as debt; "fix" → re-implement → re-review
               until a fresh pass finds nothing. Exit only when tests are green AND review converged. "Nothing blocking" ≠ clean.
               **Review is the fixed closing step and must leave an artifact**: write
               `runs/<date>-<slice>/review.md` (or the spec's `## Code review` section) with five dimensions —
               concurrency/races · boundaries and safety · performance · comments/wording · test coverage —
               each either a finding (with route) or "checked, none"; the performance line also covers elegance (bloat, duplication,
               needless layers, **surgical vs rewrite**, **framework reuse vs reinvent**). The reviewer (or the main thread preparing the brief) **Reads** the elegance + performance sections of
               `code-review-fallback.md` before reviewing; a brief that does not name performance and elegance is incomplete — do not
               spawn it (`references/review-brief.md`). A bar-count-only summary (e.g. "必改 0 / 应修 0") without the five dimension
               lines is `review✗`. A review that lives only in chat does not exist:
               no artifact → report `review✗`, and Stage 4 refuses to commit.
4. SHIP        pre-ship checks by change type → wording scan of slice diff + spec to zero → .gitignore check → commit → push (per `auto_push`, below) → **open the MR when a forge is bound** → aggregate review across all commits (main thread).
               Hook rejects → stop and report; failed push is not a ship failure. User-WIP files: back up, never stash, replay only your hunks.
5. DISTILL     (skip for docs / config / tweak) record `gate2-record.distill` = `<n> lessons → <where>` or `none: <reason>` — checked by `receipt-check.py`; capture ≤3 one-line lessons into the spec's `📝 待整理` block per slice; write them into <prefix>-frame / -frame-<module>
               / -frame-test / -frontend only on a consolidation trigger (neuron-looper-harness/references/doc-cadence.md).
               neuron-looper-* skills stay generic: no dates, no project names.
```
