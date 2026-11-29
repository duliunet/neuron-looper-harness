# Toolchain probes (harness hook + Remotion + machine)

> neuron-looper-initialize reference. **Read when**: generating or upgrading a milestone, before the first loop.

Three companion capabilities decide whether the first discussion round runs at full fidelity:
the agent's per-turn hook (entry anchor) and the Remotion skill family (PM prototype stills).
Probe both read-only, record both, install neither without consent.

## 1. Harness hook

**Runtime detection (v66), before the probe**: the model self-reports which agent it runs in (OpenCode, Codex, …); unsure → ask the user; never read environment variables for this. Record `agent_runtime: opencode | generic` in the instance `references/project.md` looper-project block (missing = `generic`). opencode 有插件兜底；generic 无插件，同一清单由模型执行；规则不变. Only `opencode` continues to the probe + consent for `opencode-context`; `generic` records `opencode-context=not applicable`.

Detect the agent and probe for a per-turn context hook; choose A/B/C. Full procedure and
adapter contract: `references/harness-hooks.md`. Record the one-line result in the instance's
`references/repo-map.md` (replace any `Goals | goal/cron=...` line with `Context | opencode-context=...`). On a new machine the probe is followed by an **install**, not just a
record: `references/machine-migration.md` §3 ③ installs the OpenCode `opencode-context` bundle by hand
(consent → one provider only → self-tested → copy → compare; steps in `neuron-looper-harness/assets/opencode-context/README.md`).

**Install is a separate, gated step (v61).** The probe decides whether an entry-pack may exist at
all: only OpenCode with a `green` probe **and** explicit consent constructs or installs the
`opencode-context` bundle, and that same round runs `node --test` in its directory. Codex, Gemini CLI
and an unknown agent construct and install nothing (`references/harness-hooks.md` §7 matrix);
record `opencode-context=skipped` when the user declines and `opencode-context=not applicable` when the
harness cannot host it — never install the bundle there. The advisory spec lock is
harness-independent and optional: `neuron-looper-harness/scripts/spec-lock.py` runs on every harness
where Python 3.8+ is present and is recorded as `spec-lock=available` (`missing` without Python).

## 2. Remotion (PM prototype stills)

The PM skill renders two or three direction stills with Remotion before Gate 0. If the skills
are missing, the PM falls back to ASCII wireframes marked `prototype pending` — acceptable, but
surface it at setup instead of discovering it mid-discussion.

Probe, read-only:

- the host's available-skills list contains `remotion-best-practices` (judge by the list the
  agent actually receives, not by guessing directories);
- `node` and `npx` are on `PATH`;
- the project's prototype workspace exists when the project defines one.

Decision (one question panel):

| Choice | Meaning |
|---|---|
| **install now** | follow `neuron-looper-pm/references/prototype.md` (official install command; proxy when the user needs one), then re-check the list |
| **ASCII for now** | record `missing`; the PM marks `prototype pending` and keeps discussing |
| **skip** | record `missing`; the user accepts text-only directions |

Never install silently, and never write Remotion code from memory. After an install the skill
may only appear in the list after a new session starts — say so instead of re-scanning forever.

## 3. Machine-level prerequisites (new machine / new clone)

`repo-map.md` records the *domain* (repos, remotes, owners, toolchain versions), but a machine also
needs things that file never carries: the credentials file, the agent-side plugin, the script
interpreters, a writable worktree base. Missing any of them surfaces hours later as "the skill is
broken". Check them read-only before the first loop, by hand, one row per check below
(`OK` / `WARN` / `FAIL` / `unknown`). Never install, never write, never print a secret value. A check
this OS cannot answer (e.g. the `/tmp` filesystem type outside Linux) is `unknown`, not `FAIL`.
Probe the remote and the API only when the network path itself is in question:

| Group | Checks | Typical fix |
|---|---|---|
| interpreters | `git`, `python3` ≥ 3.8 (`py` / `python` on Windows; term checker, optional spec lock), `node` ≥ 18 (plugin only) | none needed: a missing one means its script is skipped and the written checklist is walked by hand; record `unknown`, not a failure |
| workspace | `.vscode/docs`, `.vscode/skills`, prefix + `.active-spec` resolves | clone the workspace repo, re-point `.active-spec` |
| credentials | `.vscode/.env` exists with `GITLAB_TOKEN` / `GL_API` (presence only) | create the file; do not commit secrets |
| repos | every repo path exists as a git working tree (+ branch / dirty count) | `git clone` it at the path `repo-map.md` records |
| remote (`--remote`) | `git ls-remote` per repo | ssh key, host, or proxy |
| plugin | agent plugin dir has `index.js` / `entry-pack.js` / (`checkpoint.js`) | install the workspace plugin; without it the entry anchor and the 30-call self-check are inert |
| temp | `/tmp` filesystem type (Linux `findmnt`; skip elsewhere), `$HOME/tmp` exists | `/tmp` on tmpfs (RAM) → keep worktrees and `TMPDIR` under `$HOME/tmp` |
| API (`--api`) | `GL_API/version` returns 200 with the token | wrong port / expired token / proxy |

A `WARN` on the plugin or on `/tmp` is acceptable to start with — write it into `repo-map.md` so the
next session does not re-diagnose it.

## 4. Record

Append one line to the instance's `references/repo-map.md` (create the file when absent):

```
Toolchain | harness=<A|B|C>/<green|red|unverified> | remotion=<installed|missing>/<install|ASCII|skip> | node=<ok|missing> | spec-lock=<available|missing> | agent_runtime=<opencode|generic>
```

Upgrade mode re-probes both. A dependency that disappeared is reported and downgraded, never
silently kept.
