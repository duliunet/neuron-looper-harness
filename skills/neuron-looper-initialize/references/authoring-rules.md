# neuron-looper-initialize — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Output language (user ruling).** Every
> skeleton-family skill — `neuron-looper-*` (initialize / harness / engineering /
> bg-memory / crew / gitlab / pm / core, incl. their merged references) — is written in **English**, prose and
> trigger words and quoted rulings included. Chinese survives in them **only
> inside artifact templates** — text the skill writes into a spec, a note, a
> README, a ticket, or a generated milestone and later greps back (spec status
> words, `🏗 奠基记录` / `💸` ledger lines, gear names, the version stamp, label
> strings, the panorama / README skeletons). A label the skeleton merely *talks
> about* is English; a token it *emits and reads back* keeps its Chinese form. Generated `<prefix>-looper-milestone` instances are domain flesh,
> not skeleton: their prose follows the target project's language — `neuron-looper-milestone`
> included, since it is a project instance, not the skeleton. Everything any of
> them emits to the user follows the user's current language (`neuron-looper-core/references/language.md`).
>
> **Authoring rule for skeleton-family skills (user ruling; applies to every edit, not only generation).**
> Everything except `neuron-looper-milestone` (and other `<prefix>-looper-milestone` instances) is a
> generic, shareable skill, so an edit to it must carry:
> 1. **English only** — the artifact-template exception above is the sole place Chinese may appear.
> 2. **No project content** — no product / repo / module names, file paths, symbols, hostnames or
>    incident narratives. State the mechanism; the incident that taught it goes to the instance's case law.
> 3. **No dates, commits or verdict figures** — no `(YYYY-MM-DD)` stamps, hashes, counts or measured
>    numbers as evidence. A rule's **Why** is a generic one-liner; its history goes to `CHANGELOG.md`
>    (`archive/versions.md` is frozen after v76); its dated, numbered evidence goes to the instance.
> 4. **Self-check before commit**: grep the touched skill for `20\d\d-\d\d-\d\d`, 8+ hex hashes, CJK
>    outside backticked templates, and project vocabulary; every hit is fixed or is a template token.
> 5. **Project facts ride in `<system>.local.md`, never in a tracked file**: a reference that names a
>    real deployment — hosts, ports, node ids, versions, customer or case names, dated evidence —
>    is split into a gitignored `<system>.local.md` beside the shareable file. The tracked file keeps
>    the method and uses `<placeholders>`; `projects.md`-style routing points at the local name and
>    says what to do when it is absent. Same rule for fixtures: no real host, customer or commit
>    in a test. Why: a cloned family skill must not carry someone else's deployment, and a recipe
>    that cannot run for the reader is noise, not knowledge.

Generates a `<prefix>-looper-milestone` skill: the end-to-end self-driving loop
that carries one domain-level change from "should we even do this" through
implementation, gated verification, verdict, and corpus write-back. The skeleton
in `references/skeleton/` is domain-invariant; the flesh (case law) must grow from the target
project's own loops — never transplant another domain's case law.
