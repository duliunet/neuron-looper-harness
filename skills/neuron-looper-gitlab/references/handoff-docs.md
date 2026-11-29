# §5.6 Handoff deliverables to another team

> neuron-looper-gitlab reference. **Read when**: shipping a design or interface document to another team through the tracker
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

### 5.6 ★ Handoff deliverables: shipping a design/interface doc to another team

§5 covers **reporting work you finished**. This covers the other direction: the user asks you to
**hand a counterpart team a document** — an architecture diagram, an interface contract, a call-flow
walkthrough. Different audience, different failure modes, so it gets its own recipe.

**The audience is not the user.** They have never opened your specs and do not share your vocabulary.
Everything below follows from that.

#### The five-part skeleton (in this order — the order is the point)

| # | Part | Why it earns its place |
|---|---|---|
| 1 | **One-line summary** + the single most-likely-to-trip-them fact | They read one line before deciding how carefully to read the rest |
| 2 | **★ The thing they will get wrong** | See below — this is the part that decides whether the integration works |
| 3 | **Architecture diagram** (`flowchart`) | Which components exist, who talks to whom, over what transport |
| 4 | **Call-flow diagram** (`sequenceDiagram`) | The actual ordered steps, phase by phase |
| 5 | **Interface table + parameter shapes + status table** | The reference they return to later |

Then close with **the open questions stated explicitly**, so the reply comes back in one round
instead of three.

#### Part 2 is the one that matters — surface the implicit precondition

A diagram shows *what connects*; it does not show *what the caller must do*. The gap between
those two is where integrations die. **Ask yourself: reading only my diagrams, what would a
competent stranger assume that is false?** Then put that at the top, before the diagrams.

Example: a handoff doc had correct diagrams and a correct interface list.
The user asked, on reading it, *"so do they just call Open and indexing starts automatically,
or must they call Parse manually?"* — **the doc never said.** A reader following the sequence
diagram top-to-bottom would have assumed opening the source kicks off the work, then waited
for data that never came. The fix was a dedicated section placed **before** the diagrams:
which calls are pure setup, which one actually does the work, and the minimal call sequence
end to end. Nothing in the original was wrong; the load-bearing fact was simply absent.

Recurring instances of this class — check each one explicitly:
- **Does opening/binding/registering trigger the work, or is a second explicit call required?**
- **What is the true completion signal?** Not "the progress value" if the framework has a task
  state field; verify which one the framework actually uses, in the framework's own docs.
- **Two things share a name and are not the same thing.** If your own system has an internal
  mechanism whose name collides with the thing they asked about, say so in a table and state
  plainly which one they must call and which one they can ignore — otherwise they will ask, or
  worse, call the wrong one.

#### Every mermaid diagram gets parsed locally before it is posted

A broken diagram renders as a bomb icon and costs the counterpart a round-trip. **Source review
does not catch this** — observed: a syntax error survived a careful read-through and
was found only by the counterpart's screenshot.

```bash
npm install mermaid@<version the host renders> jsdom --no-fund --no-audit
# t.mjs — jsdom provides window/document, then mermaid.parse(src)
#   ⚠ node 22: `global.navigator` is getter-only; do not assign it, just omit that line
node t.mjs diagram.mmd     # a failure prints the exact line and column
```

The parse error names the offending line directly — far faster and more reliable than staring
at the source. **Test every diagram in the document**, not just the one you suspect: in the
one case the architecture diagram was fine and only the sequence diagram was broken.

Traps found so far, in mermaid 10.x:
- **`;` inside `Note over` text terminates the note** — mermaid reads it as a statement
  separator and parses the remainder as a new statement. Use a dash or comma. (Full-width `；`
  untested; avoid it too.)

**Re-verify after every edit, including edits that only add prose.** The failure was
introduced by a later "just adding a clarification" pass; the original posted fine. Editing a
document carries regression risk exactly like editing code.

#### Writing rules for this audience

- **No in-house jargon.** Every term the counterpart has not used first gets expanded or replaced.
  Internal names for internal machinery ("the KV store", "the index library") are fine only when
  the sentence also says whether they need to care about it.
- **When you tell them a design is deliberate, give the number.** "We do not push file rows in
  batches" invites argument; "batch-pushing can exhaust the parse service's image
  handles, against 4m10s for a clean scan of the same 739k-row image" ends it. Confidential
  discipline (§3.6) still applies — **keep the measurements, drop the identities**.
- **A known defect of your own goes in as a marked note, not omitted.** State it, state that it
  does not affect them, state that you will fix it. Hiding it costs more when they hit it.
- **End with a status table** — per capability: ready / partial / awaiting-your-answer. It tells
  them what they can start on today without another round of questions.

#### Mechanics

Create it as an issue in the tracker project (§4.1b) following the project's own title shape and
label vocabulary (§3.5 — discover them, never invent). Update it in place with `PUT` as facts
change, and **re-read after the PUT to confirm** (§3.5.5 — an empty response body does not prove
the write landed). Corrections to a document the counterpart is already reading are urgent:
the wrong version is actively misleading someone.

---
