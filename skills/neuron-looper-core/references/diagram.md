> neuron-looper-core reference (formerly the standalone diagram skill; `assets/` paths below are relative to `neuron-looper-core/`). **Read when**: explaining a call chain / root cause / design fork / UI change, before an option question whose options differ in structure, or a milestone-close figure.

# Neuron Looper Diagram

> Output language: everything this skill emits to the user follows the host project's
> convention (default: Simplified Chinese). This file stays English because it is a
> generic, shareable component.

## Why this component exists

Prose describing structure forces the reader to rebuild the topology in their head:
who calls whom, where it breaks, what changed between two versions. That rebuild is
slow and error-prone — two people reading the same paragraph often end up with
different pictures.

One SVG fixes the structure on paper. Both sides then argue about the same picture,
and disagreement becomes visible immediately.

**Default move**: when explaining a path, a root cause, a design fork, or a UI change,
draw first, then add two to four lines of orientation. The picture carries the
structure; the text only points at it.

## When to draw

| Situation | Diagram |
|---|---|
| Root cause, call chain, data flow ("why does it fail here") | **Chain diagram**: boxes, arrows, the break highlighted |
| Two paths both fail, or before vs after ("what is the difference") | **Comparison**: two lanes, one colour system |
| Recurring states (running → cancelled → residue) | **State machine**: states plus transition conditions |
| Sequence questions (who runs first, timeouts, retries) | **Sequence diagram**: participants vertical, messages numbered |
| How a screen should change ("what should this page look like") | **Wireframe**: regions, control placeholders, annotations — not a visual mock |
| Before a choice question whose options differ in structure / flow ("which of these do you want") | **Option diagram**: one lane per option, same start point, lane name = the panel option name word for word (plain words, no A/B/C or P1–P3); recommended lane green outline; cost/risk as a note at the lane's right. Start from `assets/option-template.svg` |

Do not draw: a one-line fact, pure copy edits, a single question with no structure.
Drawing has a cost; do not inflate simple answers.

## Workflow (five steps)

1. **Write the one-sentence subject first** — the question the diagram answers, as the
   title (e.g. "Text rendering pipeline — where compressed bytes reach the UI"). If you
   cannot write it, you are not ready to draw; think first.
2. **Pick the type** from the table above. Most debugging rounds are a chain diagram or
   a comparison.
3. **Hand-write the SVG.** Do not depend on graphviz or a mermaid CLI: whether the
   machine has them is unpredictable, and hand-written SVG is both faster and more
   controllable. Start from `assets/flow-template.svg`.
4. **Persist it**: `runs/<domain>/<ticket-or-topic>/flow.svg`, plus a one-line
   `README.md` in the same directory saying what question the diagram answers and where
   the data came from. A diagram is reusable evidence, not a chat attachment.
5. **Present it inline**: render a PNG beside the SVG and embed it in the chat message
   itself — a preview pane, a tool card or a bare path is not delivery (a real session lost
   one of three option images that way).
   - Render: `magick -density 144 -background white flow.svg flow.png` (ImageMagick's
     librsvg delegate; CJK needs `Noto Sans CJK SC` first in the font stack). Fallback:
     `google-chrome --headless --screenshot=flow.png --window-size=W,H file:///abs/flow.svg`.
   - Check: open the PNG yourself (Read) — text not tofu, nothing clipped.
   - Embed: `![<one-line subject>](/absolute/path/flow.png)` on its own line, outside code
     fences; one image per option or one shared option diagram — count them against the
     options. Then two to four lines naming the box to look at and where the break is.
   - Open a preview tool only when the user asks or says inline images do not show.
   - UI / interaction options: Remotion stills instead (`neuron-looper-pm/references/prototype.md`,
     shared project `<ws>/.vscode/tools/remotion-proto`; `npx remotion still …`), same inline delivery.

**Code before/after (real diff)**: never render a code diff as SVG/PNG (no renderer
script, no screenshot of hunks). Chat models re-read those images as pixels and burn tokens
for worse fidelity than text. Post a fenced `git diff` (or the key hunks) plus
`git diff --stat` — the same shape as OpenCode / a normal review. The family ships no
code-diff renderer; diagrams stay for structure (flows, states, architecture, options).
Untracked files still need `git add -N` before diffing them.

## Visual rules (break these and the diagram becomes noise)

- **Semantic colour, three roles only**: normal/passing = green `#34d399`, break/failure
  = red `#f87171`, pending/attention = yellow `#fbbf24`; everything else is neutral grey
  (`#cbd5e1`, `#94a3b8`). Colour carries meaning; never use it as decoration.
- **One subject per diagram, at most nine boxes.** Split rather than cram; a diagram
  answering two questions has no focus.
- **Labels are noun phrases, not sentences**: "RDP executor `srdp.exe`" and
  "exit 1: read frame", not "here the executor tries to connect and fails". Long
  explanations go in the note lines below the figure.
- Typography: title 20, section 14, node 12, note 11; padding at least 24 px; declare a
  CJK-safe font stack when the labels are Chinese.
- Mark a break with a **red outline plus one line saying why**, not a red fill alone —
  the reader must see which step broke and what the error was.

## Templates

- `assets/flow-template.svg` — chain / break diagram: title, a row of nodes, one break,
  note lines underneath.
- `assets/prototype-template.svg` — wireframe: top bar, left navigation, main region,
  annotation legend.

A wireframe shows information hierarchy and interaction placement only (which button,
which list, where the empty state sits). Leave colour, icons and motion to the design
skills or a real screenshot.

## Anti-patterns

- **Pasting code into the diagram**: the picture carries structure, code lives in files.
  More than one line of code inside a box means the medium is wrong.
- **Code-diff images**: do not turn `git diff` into SVG/PNG for chat. Text hunks win on
  tokens, searchability and review; images of diffs are an anti-pattern.
- **Too many boxes or too deep a tree**: the reader wants a silhouette, not an
  architecture document.
- **Happy path only**: a debugging diagram must show where it breaks and where the
  failure branch goes; otherwise it adds nothing.
- **Names drifting from the code**: use the same symbols as the code and the ticket
  (`srdp.exe`, `servPort + 2`); otherwise the reader has to build a second mapping.
- **Not persisted**: a diagram that only exists in one chat message has to be redrawn
  next time.

## Close-out check

Option diagram extra check: every option has a lane, and each lane name equals the panel
label word for word.

Before sending, ask three questions: can the reader find the break within five seconds;
does the title alone say what the diagram answers; does every colour carry meaning? All
three yes — then send.
