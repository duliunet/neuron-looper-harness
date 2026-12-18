# Toolchain probes

Read before instance generation, upgrade or machine migration. Probe read-only and record missing dependencies.

## 1. Workspace anchor

Verify the instance genome, working spec and control sections per `references/harness-hooks.md`. Stop and flag any missing required input. A new instance must supply them before construction.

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
needs local credentials where applicable, the script
interpreters, a writable worktree base. Missing any of them surfaces hours later as "the skill is
broken". Check them read-only before the first loop, by hand, one row per check below
(`OK` / `WARN` / `FAIL` / `unknown`). Never install, never write, never print a secret value. A check
this OS cannot answer (e.g. the `/tmp` filesystem type outside Linux) is `unknown`, not `FAIL`.
Probe the remote and the API only when the network path itself is in question:

| Group | Checks | Typical fix |
|---|---|---|
| interpreters | git and Python 3.8+ for the verification scripts | record missing tools and perform equivalent checks manually |
| workspace | `.vscode/docs`, `.vscode/skills`, prefix + `.active-spec` resolves | clone the workspace repo, re-point `.active-spec` |
| credentials | `.vscode/.env` exists with `GITLAB_TOKEN` / `GL_API` (presence only) | create the file; do not commit secrets |
| repos | every repo path exists as a git working tree (+ branch / dirty count) | `git clone` it at the path `repo-map.md` records |
| remote (`--remote`) | `git ls-remote` per repo | ssh key, host, or proxy |
| temp | `/tmp` filesystem type (Linux `findmnt`; skip elsewhere), `$HOME/tmp` exists | `/tmp` on tmpfs (RAM) → keep worktrees and `TMPDIR` under `$HOME/tmp` |
| API (`--api`) | `GL_API/version` returns 200 with the token | wrong port / expired token / proxy |

Record any warning about the temporary directory in the repo map so the
next session does not re-diagnose it.

## 4. Record

Append one line to the instance's `references/repo-map.md` (create the file when absent):

```
Toolchain | anchor=<resolved|missing> | remotion=<installed|missing>/<install|ASCII|skip> | node=<ok|missing> | spec-lock=<available|missing>
```

Re-probe during upgrades. Only optional capabilities may fall back.
