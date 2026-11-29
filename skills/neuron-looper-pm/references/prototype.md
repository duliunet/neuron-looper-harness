# Prototype stills with Remotion

> **Read when**: Phase 2b prototype stills.


Procedure behind Phase 2b. Goal: one still per direction showing its key moment, in the
product line's own front-end style, side by side. Remotion is used as a React → PNG
renderer here; no video is produced.

## Contents
1. Environment check and install reminder
2. Shared project layout
3. Lifting the house style
4. Composing a direction
5. Rendering and self-check
6. Delivery in the conversation

---

## 1. Environment check and install reminder

**Step 0 — are the Remotion skills installed?** Judge by the host's list of available skills
(not by guessing at directories): `remotion-best-practices` must be in it.

| Result | What to do |
|---|---|
| `remotion-best-practices` not listed | **Recommend installing the Remotion skills** — once per session — with the official command `npx skills add remotion-dev/skills` (source: remotion.dev/docs/ai/skills; it needs internet, so run it through the user's proxy if they use one). Ask via the question panel: install now / ASCII for now. Keep discussing either way; meanwhile use an ASCII wireframe marked `原型待补`. After installing, if the skill still does not appear in the list, tell the user to start a new session. **Never write Remotion code from memory as a substitute** |
| Listed | Go on to the checks below |

Then run from the workspace root (the directory that holds `.vscode/`):

```bash
node -v && npx -v                                   # Node.js >= 18 required
test -f .vscode/tools/remotion-proto/package.json && echo proto-ok
```

| Result | What to do |
|---|---|
| `node` / `npx` missing | **Remind the user to install Node.js** and stop the prototype step (not the discussion): the platform's package manager or nvm. Mark the card `原型待补`, use an ASCII sketch meanwhile |
| Node ok, `proto-ok` missing | **Remind the user the prototype project isn't set up yet**, say what it costs (one networked `npm i`, a few hundred MB; the first render also downloads a headless Chrome), and ask via the question panel: install now / ASCII for now. Only on "install now" → ★EXPLICIT INVOKE★ `remotion-best-practices`, follow its *new project* route (non-empty folder → subfolder): run the scaffold inside `.vscode/tools/` with project name `remotion-proto` |
| Both ok | Go on |

Network notes: if the project's `.local.md` or `repo-map` names a proxy, use it for traffic that
must reach the internet, and clear proxy variables for localhost traffic; otherwise use none.

`.vscode/.gitignore` keeps `tools/remotion-proto/node_modules/` and `tools/remotion-proto/out/`
out of the repo. The rendered PNGs under `.vscode/docs/<prefix>/proto/` are small and are committed
with the spec.

## 2. Shared project layout

One project serves every product line; each prototype is one composition in it.

```
.vscode/tools/remotion-proto/
  src/Root.tsx                              registers every composition
  src/themes/<prefix>.ts                    tokens lifted from that line's styles.css (§3)
  src/protos/<prefix>/<date>-<slug>.tsx     one file per topic, exporting A / B / C
```

- Composition id: `<prefix>-<slug>-A` (ASCII letters, digits, hyphens only — ids reject CJK, so
  the topic becomes an English slug).
- `durationInFrames={1}`, `fps={30}`. Size by the direction's moment: desktop `1440×900`,
  phone `390×844`. All directions of one topic share the same size unless the direction *is*
  "move it to the phone".
- Before adding a file, look at what is already in `src/` — the user may have edited it; keep
  their changes.

## 3. Lifting the house style

Read the line's theme file and copy the CSS variable values **verbatim** into
`src/themes/<prefix>.ts`, with a comment naming the source path. Never invent
colours, fonts, or radii.

The theme source path is a per-project fact: read it from the target milestone's
`references/repo-map.md` (section on the prototype front-end style source). If that
section is missing, ask the user once and record the answer there — never in this file.

Also skim the line's `<prefix>-frontend` skill for the look beyond colours (grid background,
panel borders, glow on the active state, monospace numbers) and reproduce those traits.
Fonts: use the families named in the variables; if one is a web font, load it the way the
Remotion markup guidance says.

If the direction lands somewhere with no front end at all (an AI tool, a notification, a
command), prototype the surface the user actually sees — the chat answer in the
project's AI page, the notification on a phone, the terminal output — still in house style.

## 4. Composing a direction

- **Key moment only**: the single screen where the user would say "that's the one". No state
  variants, no navigation chrome beyond what gives context.
- **Same mock data across A / B / C**, realistic for the domain (real symbol names, plausible
  numbers), so the comparison is about the idea.
- **Interface language** follows the real front end (check whether it renders Chinese).
- A thin caption strip outside the UI area: `方向 A · <one line>` — keep it visually separate so
  nobody mistakes it for UI.
- Structure the markup as the Remotion interactivity guidance suggests, so the user can tweak
  text or colours in Studio if they want (`npx remotion studio --no-open`, proxy variables cleared).

## 5. Rendering and self-check

```bash
cd .vscode/tools/remotion-proto
npx remotion still <prefix>-<slug>-A ../../docs/<prefix>/proto/<date>-<slug>-A.png
```

Repeat per direction. Then **open every PNG yourself** before showing it and check:

| Check | Fix if not |
|---|---|
| Every colour comes from the theme file | Replace literals with tokens |
| The key moment is obvious within 3 seconds | Cut elements until it is |
| Text is readable at the rendered size | Enlarge or cut text |
| A / B / C share size and data | Align them |

## 6. Delivery in the conversation

The default delivery for every Remotion prototype still, across all product lines, is an
**inline image in the assistant's chat message**, not a tool preview or a path list.

- Embed each PNG on its own line, using an **absolute local path**, outside code fences:
  `![Direction A — short caption](/absolute/path/direction-a.png)`.
- Show **every** direction, including alternatives and the radical direction, not only the
  recommendation. Give each image a short direction label and caption in the user's language.
- Rendering and opening each PNG for self-inspection may use tools (§5). A Read result, a
  tool card, a clickable file path, or a preview-pane image alone does **not** mean the image
  was delivered in the conversation.
- **Do not open preview tools by default.** Use a preview tool or another viewing method only
  when the user explicitly requests it or reports that inline images are not visible. Explain
  the fallback rather than silently replacing inline delivery. Do not upload images or start
  an image-serving process just to deliver local stills.
- Keep the paths in the card's 【原型】 line as well, for traceability; that record supplements
  the inline images and never replaces them.
