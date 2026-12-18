# Spec control — load, calibrate, audit (condensed)

> Core reference. **Read when**: every invocation, before the lane switch (Genome → Stage 0 → 0b → Gate -1 → 0c → 0d). This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/spec-control-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
Genome   ENTRY SEED — first project file, before the working spec: Read `<inst>/references/<prefix>.genome.md` (fallback `terms.md`) once at session entry. Refresh per `neuron-looper-harness/references/read-budget.md` §3. New concept or drifted meaning → pause and ask (term-pointers §1, §3); at most 5 questions per entry. A status report always carries a short genome line.
ALIGN    ENTRY PREFLIGHT — one command resolves the genome and the working spec and prints one `Genome alignment:` line:
         `python3 <skills>/neuron-looper-core/scripts/term-gate.py --workspace <workspace> --prefix <prefix> --summary`.
         Only OK permits advancement. Copy the line into the state head. On missing inputs or any non-OK verdict, stop and resolve the inputs or
         align the spec's Terms rows with the genome (or ask the user, term-pointers §3) before any spec or code write.
         The checker is an optional helper: no Python → compare the spec Terms table with the genome by hand and
         record `Genome alignment: OK (by hand, …)`.
Stage 0  Spec is one file: load its resume blocks (`状态` + `阶段` + pending) and relevant history ("Loading and writing"),
         then load the working spec from `.vscode/docs/<prefix>/spec-*.md` (its reading-nav defines
         the current slice; see "Document placement") + HOME-COMING CHECK: parked notes in
         `.vscode/docs/<prefix>/architecture/` move into `<repo>/docs/architecture/` the first
         time the code repo is present on this device (see "Document placement")
LOCK     Optional (several sessions in one workspace only): acquire this session's advisory claim on the working spec (this file, "Session spec lock")
Stage 0a LOADING GUARD — before loading any spec of a forensic / security-sensitive line (this file, "Loading guard")
Stage 0b SPEC CALIBRATION — first invocation of a session only (this file, "Stage 0b")
Gate -1  Corpus freshness: per-symbol live/tombstone/dead audit → active-mechanism table
         + veto-record coordinate check → iron rule / lead (this file, "Veto evidence carries coordinates"); veto records
         are read from `references/case-law.md`, not from SKILL.md (v17)
Stage 0c REQUIREMENT REVIEW + HANDOFF RECAP — every invocation (this file, "Stage 0c"). Empty goal (no working spec,
         no named goal, no `[manager-tick]`) → patrol, one goal question, write the `goal-card`, stop: no preload, no
         construction, no harness call (router-detail § Entry). Otherwise: rebuild the requirement board from evidence → professional feedback → memory recap → next-step confirmation
Stage 0d GENE SCAN — the session's first invocation per milestone, user-facing lanes only (this file, "Stage 0d"): past specs not yet scanned → candidate concepts → ask the user one by one whether each joins the term table and under which parent; rejected ones are recorded 不收 and never re-asked
MODE     Entry mode switch (router "Lane switch"; detail in discussion.md / build.md): spec `状态` + `阶段` + user wording → management / discussion / construction; `阶段` names the next action, `状态` alone decides the lane; anything not unambiguously construction falls back to discussion
```

Session memory comes only from the working spec; never rebuild context from chat history or a session database.

Terms (the project genome / entry seed): every spec opens with a `Terms & Definitions` section copied from the authoritative `<inst>/references/<prefix>.genome.md` (fallback `terms.md`); the table keeps the ID column as an index. Other sections may cite a term by name or ID and carry a `依据：` line; anything said to the user uses the plain name plus a short explanation, never a bare ID. Terms enter the table only by asking the user (name · definition · parent · category); the model never adds one. Rules, entry scan, change propagation and the strict term-pointer gate: `references/term-pointers.md` (read when writing or aligning a spec, a term is new or changes, or at Stage 0d).

Experimental `spec-index-patrol` (off by default): only when the instance's `looper-project` block lists `"experimental": ["spec-index-patrol"]` and the instance has `scripts/spec-index.sh`, the Stage 0 / empty-goal patrol is that one script call over the instance's spec directory (no per-spec greps). Absent flag or script → patrol as written above.

Sections in `references/spec-control-detail.md`:
- Gate -1 — corpus freshness audit
- Spec state head + pending-decisions queue (v23)
- ▶ 状态头 (每个阶段出口重写 —— 断点续跑与上下文压缩的唯一锚点)
- ⏳ 待你决定
- Loading and writing (one file, progressive reading)
- Session spec lock (advisory, v61)
- Veto evidence carries coordinates — and expires with the code
- Loading guard — read a sensitive spec without tripping the safety classifier (Stage 0a)
- Stage 0b — Spec calibration (mandatory on the session's first invocation)
- Genome — entry seed, first project file (before the working spec)
- Stage 0c — Requirement review + handoff recap (every invocation)
- Stage 0d — Gene scan (first invocation of a session)
- Document placement — specs per prefix under `.vscode`, notes in the code repo (v15)
- Whole-spec archive (project rule)
- Keep the working spec light
