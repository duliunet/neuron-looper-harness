# Phases 1–3 — dig, diverge (with prototype stills), converge and hand off; the 🎯 card format

> neuron-looper-pm reference. **Read when**: PM is needed (Step 0 did not skip) — before the first question of Phase 1

## Phase 1 — Dig: what they say, what they want, what they refuse

Pick the directions that unlock the current block; never fire all of them. Deeper tools
(peeling layers, frequency × pain, guardrail metric, pre-mortem) are in
`references/elicitation.md`.

1. **Trigger** — why now? Ask for the most recent real occurrence.
2. **The job** — one sentence: 当 ___ 时, 我想 ___, 以便 ___. Can't write it → the need isn't clear yet. Two different sentences → two needs.
3. **The moment** — who, in which moment, on which device, with which question in mind. (When the project supplies a product lens, use its roles and moments; otherwise infer them from the repo and the user's own usage.)
4. **The workaround** — how do they cope today, and which step hurts most? That step is where the idea should bite.
5. **Frequency × pain** — rare and painless → recommend not doing it, and say why.
6. **What success looks like** — a scene three months out, ideally countable; plus one thing that must not get worse.
7. **Cost of not doing it** — if it never ships, what is lost per week/month? No answer → priority drops. (This line feeds brainstorm's 💸 ledger directly.)
8. **Boundaries** — what it must never become; the experience they can't tolerate; what must be kept.
9. **Taste anchors** — products they admire or hate, down to the specific trait.

Tricks: abstract answer → ask for an example. Solution given → ask what problem it
removes ("if we never build it, what are you worried will happen?"). Contradiction ("minimal" +
"full-featured") → ask for a ranking. "Whatever works" → offer two clearly different options.

## Phase 2 — Diverge: open the space before narrowing it

Only after the job sentence is agreed. The goal is 2–3 genuinely different directions
plus one radical option — not variations of the first idea. Use the lenses that fit:

| Lens | Question | Example |
|---|---|---|
| **Invert** | What if we did nothing, or the opposite? | Instead of a new alert page, remove the noise so the existing log is enough |
| **Change the moment** | Same need, different role or device | The on-call version on a phone is a one-line verdict, not a dashboard |
| **Change the form** | Page / push notification / an AI tool / a one-line command / a changed default / just a written note | A method exposed to the AI assistant may beat a new page (the project lens, when present, lists which capabilities can carry a form change) |
| **Go extreme** | 10× the data, zero data, a 1-second budget, phone only | Forces the core to show itself |
| **Borrow** | Does an existing mechanism — here or in another product line — already solve an analogous problem? | Reuse beats invention; cite where it lives |
| **Halve** | The smallest version that still delivers the "that's the one" moment | Usually the recommended direction |
| **Taste anchor** | How would the product they admire handle this? | Borrow the trait, not the feature list |

For each direction, give **only direction-level architecture sense**:

- **Where it lands** — display only / new data needed / business logic / cross-node / core algorithm / framework core. Lower layers touch more products and cost roughly an order of magnitude more. The project lens, when present, maps the layers to cost.
- **Cost magnitude** — low / medium / high, one reason.
- **Reversible?** — can we undo it cheaply (copy, layout, a new optional field) or not (renaming shared interfaces, stored data format, framework behaviour)?

Stop there. No full screen sets, state tables, parameter lists, or file lists — those belong to the construction lane.

### Phase 2b — Prototype stills (every direction, every time)

Whenever directions exist, each one — the radical one included — gets **one still of its
key moment**, rendered with Remotion in the product line's own front-end style. The user
reads a picture faster than any table, and seeing A, B and C side by side is what keeps
the divergence honest. Procedure (details in `references/prototype.md`):

0. **Name check first** — run Phase 2c on every label that will appear in the stills; never draw with the discussion's internal vocabulary.

1. **Check the environment** — Remotion skills installed (`remotion-best-practices` in the available-skills list; missing → recommend `npx skills add remotion-dev/skills`)? Node/npx present? Shared project at `.vscode/tools/remotion-proto/` present?
   Missing → **remind the user to install** (exact commands in `references/prototype.md` §1),
   ask before installing anything, and fall back to an ASCII sketch marked `原型待补` in the card.
   Never skip silently.
2. **★EXPLICIT INVOKE★ `remotion-best-practices`** through the Skill tool before writing any
   Remotion code — it routes to create / markup / render. Remotion from memory is not allowed.
3. **Match the house style** — lift the CSS variables from the product line's
   `<frontend>/src/styles.css` (and the `<prefix>-frontend` skill's theme section) into the
   proto project's theme file. Never invent a palette; label the style source in the card.
4. **Render stills, not videos** — one composition per direction, `npx remotion still`,
   output under `.vscode/docs/<prefix>/proto/`. Open each PNG yourself and fix anything
   off-style before showing it.
5. **Show all directions together**, same size, same data, so the comparison is about the idea,
   not the polish.

### Phase 2c — Name what the user will read (before any still is rendered)

Labels on a prototype are part of the product, not decoration. A still drawn with internal
vocabulary gets approved for its layout and rejected for its words — and by then the
discussion has been conducted in terms the end user will never understand.

**Why it goes wrong**: the names the discussion produces describe *who controls whom* in the
architecture (roles, layers, mechanisms). A reader of the screen needs names that say *what
this thing does for me*. Shipping the first set to the UI by default is the failure.

1. **List every word that will appear on screen** — headline roles, but also actions, states,
   metrics, button labels. The secondary words mislead as often as the roles do.
2. **Cold-read each one**: a first-time reader sees only the label. What would they guess?
   Write the wrong guess down next to the word; any word with a plausible wrong guess is out.
   Typical offenders: a mechanism name that collides with an everyday meaning, a metric with
   no object ("X 61%" — 61% of what?), a verb borrowed from the implementation.
3. **One metaphor family per screen**, taken from the vocabulary the page title already
   establishes. Names from two families on one screen read as two unrelated features.
4. **Offer 2–3 complete naming sets**, each internally coherent (for example: plain-functional /
   native to the page's domain / role-play), shown in the same small mock so they are compared
   in place. Recommend one and state what each costs (length, needs a tooltip, sounds like
   people rather than software).
5. **Keep a two-column glossary in the spec** — internal term ↔ on-screen label. Code and the
   spec keep the internal terms; only the screen changes. Without the glossary the two drift
   and later sessions cannot map one to the other.

Re-render the stills after the names are chosen; do not ask the user to imagine the new words
on the old picture.

**Why this doesn't contradict "stay out of execution"**: one key-moment still per
direction, shown side by side, illustrates the *need* each direction answers. What anchors a
discussion is a single detailed design; what opens it is several rough pictures at once.
Keep them at key-moment fidelity — no state variants, no pixel-perfect spacing, no real API
fields beyond what the direction needs to be understood.

## Phase 3 — Converge and hand off

1. Recommend one direction first and say why; keep the others as alternatives, and keep the radical one visible.
2. **Self-critique, briefly**: the 2 points you trust least; any inconsistency you noticed; the most likely reason this idea gets abandoned three months later (pre-mortem).
3. Ask the user to confirm or correct the card below.
4. After confirmation, write the card into the working spec (`.vscode/docs/<prefix>/`; create a spec with status `讨论中` if none exists), then:
   - **called from a milestone** → return control; the milestone's next tool call is ★EXPLICIT INVOKE★ `<prefix>-brainstorm`;
   - **invoked manually** → close with a question panel: go to `<prefix>-brainstorm` for review / keep diverging / shelve.

PM never writes code, never spawns subagents, and never flips the spec to `施工中`.

### Card format (emitted into the spec and read back — keep the Chinese tokens verbatim)

```markdown
### 🎯 需求确认单 (pm) — <日期>
【一句话定位】为 ___ 解决 ___, 让他们感到 ___
【要完成的任务】当 ___ 时, 我想 ___, 以便 ___
【核心用户与时刻】___ (身份 · 时刻 · 设备)
【现状替代】现在怎么凑合 → 最难受的一步
【成功画面】主: ___ (可数)   护栏: ___ 不能变差
【不做的代价】___ (→ 交 brainstorm 记 💸 台账)
【明确不做】___
【约束 / 已有决定】___ (每条带来源)
【方向】
| 方向 | 抓住的核心 | 放弃了什么 | 落层 · 代价 · 可逆 |
|---|---|---|---|
| A (推荐) | | | |
| B | | | |
| 激进: C | | | |
【界面叫法】| 内部词 | 界面上的叫法 | (一套比喻到底; 未定时写 待定)
【原型】A: <png 路径> · B: <png 路径> · C: <png 路径> (风格来源: <styles.css 路径>; 环境缺失时写 原型待补)
【存疑】___ (标 [推断] 的前提、未决分叉)
```
