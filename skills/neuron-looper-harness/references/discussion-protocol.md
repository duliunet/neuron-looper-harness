# Discussion Turn Protocol (single source for every discussion lane in the looper family)

> **Read when**: a discussion lane needs its turn rhythm, question form or echo discipline (brainstorm / pm / harness court close).


Applies to: every `<prefix>-brainstorm`, `neuron-looper-pm`, a milestone's discussion lane, and the harness's court close and gate questions.
**Gear override**: when the working spec is in 【自动档】 (`references/gear-mode.md`), skip routine gate / next-item question panels; use this protocol only if a gear-mode "still stop and ask" bullet fires.
Rhythm borrowed from `superpowers:brainstorming`: understand → show a recommended option plus alternatives → present in sections, asking "is this right?" after each.
Domain brainstorm skills state only their domain deltas; they never restate these rules (copies drift apart).
All user-facing text is written in the user's language; this file is English only so it stays shareable.

**Why this exists**: a discussion that consists of short abstract questions ("which pain point is it?") gives the user nothing to react to. The user cannot see what was found, why the question matters, or what their answer changed — so every answer is a guess and every correction arrives late.

## 1. One turn = four blocks, fixed order

```
① What I found     ≤3 plain-language lines + 1 diagram or 1 concrete example
                   (use words the user has used; code symbols go to the spec, not the chat)
② What I recommend one option + diagram, ✓ benefits / ✗ costs, ≤2 each
                   1–2 alternatives, one line each: what it does + why it is not the pick
③ One question     default: "Is this direction right? yes / no, because ___"
                   when the user must pick, every option states "if you pick this, then …"
④ Echo (after)     first sentence: "You chose X → the plan becomes Y, next is Z", then the next turn
```

**Example turn** (generic: a job waits a fixed 3 s after its "done" signal before closing):

```
━━ What I found ━━
Lost data packets are resent, but the "done" signal is not — so "done" sometimes
arrives before the last packets. That is why the job waits 3 s as a safety net.
    data1 ─ data2 ─ (data3 lost, resending…) ─ done ─ data3
                                              ↑ today: wait 3 s after "done"
━━ What I recommend ━━
Put "3 packets in total" inside "done"; close as soon as all 3 are in, otherwise still wait at most 3 s.
  ✓ normal case waits 0   ✓ worst case equals today   ✗ one new message field
  Alternative: close after 200 ms of silence (no new field, but 200 ms is a guess)
━━ Question ━━
Is this direction right?  yes / no, because ___
```

**Anti-example**: after reading ten files, show one diagram full of internal symbols, then ask "which pain point is it?"; when the user answers, say nothing about what the answer changed; when the user says "keep discussing", silently pick a detail and ask about it.

## 2. Additional rules

- **What to ask**: artifact first (numbers, draft, verdict table); settle all you can decide. Ask only what changes the result, needs the user's preference or principle, or overturns an earlier decision (say which). Ordinary discussion turns keep one question (§1 ③); only a gate card (sign-off, verdict-table rulings, post-review leftovers) may carry up to 3. Premise first, recommendation per §2c, custom answer allowed. No proposal yet (the need itself is unclear) → say why you ask and what the answer changes.
- **"Keep discussing" without a topic** → ask "which part?" with 2–3 candidates; never pick it yourself.
- **External-research checkpoint** — after a load-bearing batch, a ①②③ turn: feasibility card (three lines + one table) → existing-capability comparison → one question; sources stay in the spec, no URL dump.
- **Panel vs text**: blocks ①② as text first; the `question` panel carries only block ③; option text states consequences, never jargon.
- **Requirement vs genome (discussion lane).** When a user or requirement description in discussion contradicts an existing row of `<inst>/references/<prefix>.genome.md` (fallback `terms.md`) — its definition, decision method, threshold or parent invariant — pause and proactively ask the user, in plain words by term name, to choose: ① update the genome row (`neuron-looper-core/references/term-pointers.md` §5 change discipline), or ② adjust the requirement wording / scope to stay aligned with the genome. Never resolve the conflict silently and never proceed before the user decides.
- **Designs in sections** (≤ a dozen lines + a diagram each): ask "is this section right?"; next only after a yes. Flows, before/after and data paths are drawn as ASCII before any prose; node labels in the user's language.

## 2b. Option card before any choice panel

**Why**: a panel that offers "Option A / Option B" with one line each forces a blind pick — the user cannot see what either option looks like before or after, so the answer is a guess. A dismissed panel is the usual symptom.

**Every requirement / option question carries a prototype still.** Before any `question` call that asks the user to choose a requirement, direction, panel or flow, render and embed at least one still per option (or one shared key-moment still when only behaviour differs). Text-only requirement options are a process failure; if rendering is impossible, say why and use an ASCII wireframe marked `原型待补`.

Before any `question` call that asks the user to choose between options, the chat text carries an option card. Every option states:

| Item | How to write it |
|---|---|
| What it does | one plain sentence + where it lands (file / module), no symbol dump |
| Before → after | an ASCII flow or a before/after pair; **data changes show a sample** — 2–3 rows of the real output shape on each side (e.g. "user list: 78 rows → 53 rows", with the column that changes) |
| What the user sees change | which screen / report / ticket field differs; if none, say "invisible to the user" |
| Cost and risk | files touched, who else is affected, how hard to undo, cost of not doing it |

Scale by complexity:
- ≤2 options whose difference fits in one line → the card may be a single comparison table (options as columns).
- UI / interaction / report layout → prototype stills first (§5), then the card.
- Options that must be compared side by side → also put each option's ASCII sketch in the panel's `preview` field.

The panel's option descriptions only repeat what the card already said; **nothing appears for the first time inside the panel**. No card, no panel.

## 2c. Define every option before asking — no coined codes

**Why**: a real milestone session offered panels labelled `P1+P2（推荐） / 只做 P2 / P1+P2+P3`, `A / B / C / A+B 合体` and `先做 S1+S2`. The codes were never defined in the chat, so the user answered "你给我的反馈里并没有p1-p3的具体释义，我该如何理解？" and then dismissed the re-asked panel. The option images went to a preview pane, so one of the three never reached the user ("我只能看到a和c b没发给我"). A code the user has never seen is jargon (§3).

Binds every lane and both gears, panels and plain-text questions alike:

1. **No coined code before its definition.** A short code (A/B/C, P1–P3, S1–S3, 方案一/二, 甲/乙, 路线 X …) may appear only after the same message has defined it in plain words. The user must never need the code to understand the question.
2. **Option names describe themselves.** Each panel `label` is a short plain-words phrase saying what happens (recommended first, suffixed with the recommended tag in the user's language, e.g. `（推荐）`), e.g. `续跑并改报告（推荐）`, not `P1+P2（推荐）`. A code may follow only as a suffix after it was defined: `只修报告口径（P2）`. A combined option spells out its parts (`任务条说明 + 对话小结卡`), never `A+B`.
3. **Recommend on every option card (答题卡).** The recommended option is listed first and tagged `（推荐）`. A one-sentence plain-language reason appears in the card or immediately before the panel (`推荐 ①，因为 …`). If no option is recommendable, do not attach the tag; write `本次不做推荐，因为 <一句话>` and still list the options. Never invent a recommendation to fill the slot. Human-facing text uses the term's plain name, never a bare ID.
4. **Four lines per option, in the chat, before the panel** (minimum form of the §2b card): 是什么 · 改了什么 (what the user sees change, or "用户无感") · 代价/风险 · 推荐与否 + one-line reason (or the no-recommendation sentence in item 3).
5. **Diagram first when the options differ in structure or flow** (call path, states, which layer changes, before/after, screen layout): draw one option diagram (`neuron-looper-core/references/diagram.md` § Option diagram: one lane per option, lane name = the option name word for word), render it to PNG and embed it **inline** in the same chat message as `![一句话主题](/absolute/path.png)`. UI / interaction options get Remotion stills per §5. Count images against options before sending — every option must be visible. A preview pane, a tool card or a bare path is not delivery.
6. **Then ask.** Panel option text only repeats the card; nothing appears there for the first time. If the panel would hide the card (§6), end the turn after the card and ask in text.
7. **Self-check before any `question` call**: scan your draft and the panel for codes (`[A-Z]`, `[A-Z][0-9]`, `P[0-9]`, `S[0-9]`, `方案[A-Z一二三甲乙丙]`). Every hit needs a definition line above it, else rewrite — do not ask. A user reply such as "什么意思 / 没有释义 / 看不懂 / 图没发" means this rule broke: say so in one line, post the card + diagram, re-ask with self-describing names.
8. **No 开工 option** while a `⏳` row is open or the user's last reply was a question. A free-text reply → restate the goal model in one line before re-asking. Domain acronyms (RPK, SKU …) get a gloss like any code.

Card template (user-facing; fill in, keep the order). Write the filled card in the user's language. The Chinese below is one layout example, not a required language:

```text
━━ 选项说明（先看图）━━
![<一句话主题：几个选项各改了什么>](/absolute/path/<topic>-options.png)

① <选项名，大白话>（推荐）
   是什么：<一句话；落在哪个模块/页面>
   改了什么：改前 <…> → 改后 <…>（用户看到的变化；看不到写「用户无感」）
   代价/风险：<动几个文件 · 影响谁 · 能否一键回退>
② <选项名>
   是什么：…  改了什么：…  代价/风险：…
③ <选项名>
   …
推荐 ①，因为 <一句话>。
━━ 问题 ━━
选哪个？（面板选项名与上面逐字一致）
```

When no option is recommendable, use the same card without any `（推荐）` tag, and end with:

```text
本次不做推荐，因为 <一句话>。
━━ 问题 ━━
选哪个？（面板选项名与上面逐字一致）
```

## 3. Jargon → plain words

**A term may appear in the chat only if the user used it first, or it is explained in plain words in the same sentence.** The spec keeps the precise symbols. The milestone genome (`<prefix>.genome.md`, fallback `terms.md`) is the source of names and the entry seed: use a concept's table name (never a former name, never a bare ID, never a name with an ID in parentheses). If discussion surfaces a new concept, or a used meaning no longer matches its row, pause and ask the user (`neuron-looper-core/references/term-pointers.md` §3) before going on; only a user answer updates the seed; at most 5 questions per entry.

| Internal term | Say instead |
|---|---|
| arm A / arm B | old version / new version (before / after) |
| furnace, ignition, burn | run a test, run a 30-minute test |
| verdict power / no verdict power | can this test tell us anything |
| veto vote, ballot | risk of changing vs loss of not changing |
| gear (parameter tuning / pure refactor / paradigm rewrite) | small parameter change / tidy code without changing behavior / replace the whole thing |
| gate, court | check, review |
| slice | this small step |
| keep / needs premise / veto | replace the verdict word with a "change vs don't change" comparison diagram |
| tombstone, corpus, receipt, grounding record, question numbers | never in the chat (spec only) |
| identity switch | a switch that restores the old behavior in one step |
| self-coined codes: A/B/C, P1–P3, S1–S3, 方案一/二, `A+B` | the option's plain-words name (§2c); a code only as a suffix after it was defined |

## 4. Where the checklists live

```
      internal self-check (user never sees it)           what the user sees
  ┌──────────────────────────────────────┐
  │ the veto questions                    │──┐
  │ risk of changing vs loss of not       │  ├──▶  turn blocks ① found / ② recommend
  │ do old vetoes still hold              │──┘      (conclusions rewritten in plain words)
  └──────────────────────────────────────┘
                   ▼
        spec file (full record: tables, symbols, coordinates)
```

- A veto question you cannot answer → never say "stuck on question 6"; turn it into block ①: "I don't yet know how much changing would save, because ___", then ask in block ③ one concrete question the user can answer.
- The user must decide whether to change → one "change vs don't change" comparison (benefits / costs / worst case for each).
- The spec still records every veto question, veto record and cost-of-inaction row, for later sessions.

## 5. Front-end / design topics: prototype first

```
does the topic involve screens / interaction / visuals?
   ├─ no  → block ② = text + ASCII diagram
   └─ yes → Remotion skills installed? (`remotion-best-practices` in the available-skills list)
            ├─ no  → recommend installing them, once per session: `npx skills add remotion-dev/skills`
            │        panel: install now / ASCII for now; either way the discussion continues on an
            │        ASCII wireframe marked "prototype pending"; still not listed after install →
            │        tell the user to start a new session
            ▼ yes
            render stills via the procedure in `neuron-looper-pm/references/prototype.md`:
            environment check (Node + shared proto project) → ★EXPLICIT INVOKE★ remotion-best-practices
            (it routes create / markup / render; no Remotion from memory) → apply the product
            line's front-end CSS variables → `npx remotion still` → open each PNG yourself first
            → block ② = prototype stills (recommended 1 + one per alternative, same size, same data)
            → block ③ "is this right / what should change" → revise the still and show it again
            Node or proto project missing → remind the user to install (prototype.md §1);
            meanwhile use an ASCII wireframe marked "prototype pending"
```

Discuss over the picture, not over a description of it.

Prototype delivery follows `neuron-looper-pm/references/prototype.md` §6: embed every still
in the chat message; preview tools are not the default delivery channel.

**New user-visible surface = a PM pass** (standing rule): a slice that adds a page, panel, card or in-chat control first invokes `neuron-looper-pm` for **2–3 direction stills** and the user picks one; a single still drawn by the engineer does not replace that pass. The pick is recorded in the spec as `PM 原型: <path> · 用户选 <direction>`, and the construction lane refuses the slice without it.

## 6. Sign-off card: summarize the spec before any approval ask

Every other confirmation / approval ask, and every progress report, carries the short Design + Alignment lines of `references/status-report.md` §2b.

**Trigger**: any panel whose answer authorizes work — Gate 2 spec sign-off, a milestone's "start building" handoff, a framework-repo change proposal (milestone discipline zero), a >10-min smoke/soak plan. **Before** that panel, post the card below as text in the chat. The panel then asks only "approve / change ___ / not now".

**Why**: the user reads the chat, not the spec file. Opening the source `.md` to find out what is being approved is slow and hard to read; an approval given without the card is an approval of something the user never saw. "It's in the spec at <path>" is not a summary.

```
━━ What you are approving ━━
Goal     one sentence, in the user's words: what will be different afterwards
Change   ≤3 lines: which part changes (plain words; at most one file name)
Flow     one ASCII diagram: before → after, or when/where the new behaviour fires
You get  ✓ ≤2 benefits
You pay  ✗ ≤2 costs / side effects (lost capability, config the user must change, behaviour that shifts)
Not done ≤2 lines: what stays out of scope
Proof    how we will know it works (which test / smoke, in one line)
Undo     how to revert (switch / one commit)
Your part what the user must do themselves (edit a config, deploy) — or "nothing"
```

Rules:
- **Merge a redundant Gate 2 panel (work-kinds.md §2b.3)**: if the user already authorized the same scope this round (开干 / go / take over / approve / 按方案改) and Gate 1 for that scope is confirmed, post this card as a **report** in the same turn and do **not** open a second "approve / change / not now" panel. Quote their words in the `gate2` marker. Scope growth, tier/gear change, or framework-substrate touch cancels the merge — ask again.
- **The card is its own reply; the panel waits for the next turn**: a panel posted in the same turn renders on top of the card and hides it, so the user sees a question with nothing to approve. Post the card, end the turn, and let the user answer in text ("approve" / change ___ / not now); open a panel only if they ask for one.
- ≤ ~15 lines including the diagram; no `file:line`, no internal symbols beyond one file name, no jargon the user has not used.
- Every decision the user already made this round appears in the card as a settled fact ("you chose X → so Y"), not re-asked.
- Costs are never omitted to make approval easier; if a cost is unknown, say "unknown, will measure in <proof>".
- The card is generated from the spec's state head, decisions list and current workable item — not from memory; if the spec and the card disagree, fix the spec first.

## 7. Brainstorm close: required alignment-report page

**Hard rule.** A brainstorm discussion usually has several questions in one batch. When that batch has been asked and the model judges the batch can be closed, deliver one alignment-report page right away. Do not wait for the user to say the discussion is finished, to start building, or to shelve it. It is an openable Page, kept short. Write it in the user's preferred language; if none is set, use the language of the current discussion. Do not hardcode one language. A chat summary, or leaving the discussion draft only in the spec, does not replace it.

Form only: an openable page, concise, with figures, and one table of settled definitions. Do not copy any project's model definitions into this generic rule.

- Open with one sentence that states the aligned conclusion.
- Prefer figures.
- One table of settled definitions: number, definition, conclusion, status and decision time.
- Do not list the model's own extra reading as still to be aligned. List only definitions the user has settled, and items the user named as still open.

Full text lives in `neuron-looper-brainstorm/references/veto-cost-output.md` §6, "Required alignment-report page when a question batch can close". Project `<prefix>-brainstorm` instances do not restate it.

