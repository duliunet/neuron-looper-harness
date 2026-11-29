# New-machine migration

> neuron-looper-initialize reference. **Read when**: a fresh clone, a second machine, a reinstall,
> or an existing workspace whose per-turn hook is not installed. Entry point from `SKILL.md`
> §2b; hook mechanics live in `references/harness-hooks.md`, companion capabilities in
> `references/toolchain-probes.md`.

## 1. What "migrated" means

Three signals, in this order:

1. the machine probe is clean (or warn-only, with every warning written down);
2. the per-turn hook is installed **and verified** — not merely copied;
3. every instance in use is upgraded to the skill's current skeleton version.

Migration is not generation. An instance carries case law that cannot be rebuilt, so a new
machine runs **upgrade mode** for each instance; regenerating over one destroys the only thing
worth keeping.

## 2. Asset classes

| Class | What it contains | How it moves | Never |
|---|---|---|---|
| **Tracked** | skill directories, specs and notes, the instruction file, a prototype project's manifest and lockfile | clone / checkout | — |
| **Machine-local, untracked** | the credentials file, the agent's global plugin directory, pointer files, installed dependencies | hand copy, or an installer that asks first | commit, paste into chat, or bundle with a skill |
| **Rebuildable** | the PM's companion skill family, node dependencies, a headless browser for rendering | official install command, once per machine | "copy it over" from another machine's cache |

A machine is not migrated because the repository is: the plugin directory and the credentials
file live outside every repository, so a clone alone reproduces the *skills* and nothing else.

## 3. Order

### ⓪ Inventory (read-only)

```bash
bash <skills>/neuron-looper-initialize/scripts/machine-probe.sh -w <workspace> [--repos "a b"]
```

Collect the FAIL / WARN rows first, fix nothing yet. Add `--remote` / `--api` only when the
network path itself is in question (they cost time and can fail for proxy reasons that have
nothing to do with the migration).

### ① Workspace

Clone or check out the workspace; confirm `.vscode/skills`, the spec subdirectory for the
prefix, and the instruction file exist. Re-point the pointer file (`.active-spec` by default)
when the checkout moved — Stage 0 resolves the working spec through it.

### ② Credentials (presence only)

Copy the credentials file by hand, keep it out of version control, and confirm the probe sees
it. Never print values, never route it through chat, a skill directory, or a plugin.

### ③ Hook — the goal-cron bundle (OpenCode only)

The per-turn hook ships inside the `goal-cron` bundle; the standalone `hook-anchor` adapter and
`install-hook.sh` were retired on 2026-10-31. Mode A is a global plugin, so it needs the user's
consent (`references/harness-hooks.md` §3), and the anchor must stay readable from disk with or
without it. Install, verify and roll back as in ③b; other agents stay on mode B.

After installing: **restart the client**, then record the mode and path
(`references/harness-hooks.md` §5). The bundle's own `node --test` is the gate; an observed
injection is a first-loop spot check. A plugin upgrade is a contract change: sync
`references/harness-hooks.md` §7, the checklist and the install/probe docs in the same pass.

### ③b Goal / cron (OpenCode only — probe first, ask before installing)

Two session-scoped capabilities live outside the skeleton: `goal_*` (a continuing goal with a
round budget) and `Cron*` (scheduled prompts for the management lane). Probe the tool list the
agent actually receives: both `goal_start` and `CronCreate` present → installed, record it.

**Probe before this step, every time.** Detect the harness first (`references/harness-hooks.md`
§1) and probe its hook surface read-only (§2). Only an **OpenCode** machine with a `green` hook
probe may construct or install this bundle, and only with the user's explicit consent; the same
round runs the bundle's own `node --test`. On Codex, Gemini CLI or an unknown agent: do not run
this installer and do not construct a plugin — record `goal/cron=skipped` (the user declined) or
`goal/cron=not applicable` (the harness cannot host it). A newer bundle version never justifies
building a plugin for an unproven hook surface.

Missing → **ask the user**; never install on your own:

| Choice | Meaning | Effect |
|---|---|---|
| **install now** | carry the bundle from a machine that has it, then run the installer | goal / cron tools and the continuation loop become available |
| **skip** | the user does not need them on this machine | record `goal/cron=skipped`; manager scheduling degrades to manual ticks |

```bash
scripts/install-goal-cron.sh                    # plan only (source: the harness skill's canonical copy)
scripts/install-goal-cron.sh --yes              # apply
scripts/install-goal-cron.sh --verify-only      # check only
scripts/install-goal-cron.sh --from <dir>       # another source (workspace copy, old machine)
```

Facts the installer makes explicit, all load-bearing:

- **OpenCode only.** Other agents are out of scope by ruling; there is no Codex / Gemini branch.
- **The bundle includes its own per-turn hook.** goal / cron and the anchor live in one plugin,
  so this bundle *replaces* the standalone anchor adapter — installing both injects twice per
  request, and the installer refuses on that conflict. Choose one: bundle (hook + goal + cron)
  or anchor only.
- **One canonical copy, shared through the repo.** The bundle lives with the harness skill at
  `<skills>/neuron-looper-harness/assets/goal-cron/`, so a clone of the skills carries it and the
  installer finds it without arguments. The installed copy under the client's global plugin
  directory is a deployment, not a second source: edit the canonical one and reinstall. A
  workspace copy at `<workspace>/.vscode/plugins/<plugin>/` or an explicit `--from` also works.
- **The bundle carries the advisory spec lock reader (v61).** The same plugin prefers the
  session's own lock, refuses another live session's claim (`spec-locked`) and releases on the
  session-end hook. The lock itself is written by a harness-independent CLI, so a Codex / Gemini
  machine gets the same claim discipline without a plugin.

### ③c Spec lock CLI (every harness)

The advisory per-spec lock is a file plus a CLI, not a plugin feature: a harness without a hook
still acquires and releases through the same commands, and the OpenCode bundle only *reads* what
the CLI wrote.

```bash
<skills>/neuron-looper-harness/scripts/spec-lock.sh acquire <spec> [--ttl 1800] [--force]   # claim, renew, or take over
<skills>/neuron-looper-harness/scripts/spec-lock.sh heartbeat <spec>                        # renew in place
<skills>/neuron-looper-harness/scripts/spec-lock.sh release <spec>                          # normal close / session end
<skills>/neuron-looper-harness/scripts/spec-lock.sh status [--prefix P] [--json]            # who holds what (expired included)
<skills>/neuron-looper-harness/scripts/spec-lock.sh gc [--prefix P]                         # drop expired locks only
```

Owner: `--owner` > `OPENCODE_SESSION_ID` > `NEURON_LOOPER_SESSION` > `<host>:<pid>`. A lock lives
at `<spec-dir>/.spec-locks/<spec-stem>.json` and is gitignored; it never blocks reading or
editing the spec. Acquire at Stage 0, release at close / wrap; an abnormal end is covered by the
TTL and `gc`, never by deleting another session's lock. On OpenCode the entry pack reads it
automatically.

### ④ Companion capabilities

Follow `references/toolchain-probes.md` §2: the PM's still-rendering skill family is judged by
the skills list the agent actually receives, and the prototype project is rebuilt with its own
package manager. Ask before installing; a missing family degrades the prototype to an
ASCII wireframe, it does not block the loop.

### ⑤ Record the machine

One line per group in the instance's `references/repo-map.md` (create the file when absent).
`Harness hook`, `Goals`, `Toolchain` and a `Machine` line naming the host class and what was
carried by hand — never a secret value:

```
Machine      | <host label> | carried: credentials, plugin, pointer | probe=<clean|warn>
Harness hook | <agent> | <A|B|C> | <adapter path or none> | <green|red|unverified>
Goals        | goal/cron=<installed|skipped|not applicable> | <bundle path or none> | <green|unverified>
Toolchain    | harness=<A|B|C>/<green|red> | remotion=<installed|missing>/<choice> | node=<ok|missing>
Lock         | spec-lock=<available|missing> | <claimed spec or none>
```

### ⑥ Upgrade the instances

Run this skill's upgrade mode for every prefix in use, auditing only the deltas newer than each
instance's stamp (`references/versions.md`). Skeleton in, flesh untouched; sibling brainstorm and
testcase upgrade in the same pass.

## 4. Green means

Green **for the record** is the installer's self-test. The injection rows are first-loop spot
checks: a session that never runs the loop may legitimately show no injection, which is not a
defect.

| Check | Green |
|---|---|
| machine probe | exit 0, or warn-only with every warning recorded |
| installer verify | prints `OK: adapter present, config parses, tests pass` — this is the record's gate |
| goal / cron bundle | OpenCode with a green probe: `install-goal-cron.sh --verify-only` prints OK, **or** `goal/cron=skipped` was the user's explicit choice *(ask first)*; any other harness: `goal/cron=not applicable`, nothing installed |
| spec lock | `scripts/spec-lock.test.sh` passes; `status` shows this session's claim (or no lock is expected); the CLI is available on every harness |
| construction-state spec | entry pack **and** `[checkpoint N]` appear after the threshold *(spot check)* |
| discussion-state spec | entry pack only, checkpoint held back by design *(spot check)* |
| workspace without a pointer | nothing injected, request completes normally *(spot check)* |
| another session's live lock | no pack, one `spec-locked` hint naming the holder *(spot check)* |
| anchor on disk | the status head and slice card are readable without the hook |

## 5. Triage

| Symptom | Cause | Fix |
|---|---|---|
| Nothing injected after a successful install | the client was not restarted | restart, then re-check in a new session |
| Two packs per request | two providers (this adapter plus another plugin) | keep one; `--verify-only` the keeper |
| Checkpoint never appears | spec status is not a construction state, or `checkpointEvery` is `0` | expected for discussion; raise from `0` deliberately |
| Pack injected but empty/partial | pointer missing or unresolvable, or `sections` do not match the spec headings | fix the pointer; set `--sections` |
| Installer refuses with exit 3 | a directory already exists | `--verify-only`, or `--force` (backs up first) |
| Goal/cron installer exits 5 | the standalone anchor adapter (or another hook provider) is present | keep one provider: remove the adapter, restart, then install the bundle |
| Goal/cron installer exits 1 | no source bundle on this machine | keep the plugin under `<workspace>/.vscode/plugins/`, or pass `--from` once |
| Entry pack missing in one session only | another live session holds that spec's advisory lock | `spec-lock.sh status`; wait for the TTL or agree on `--force`, never delete the file silently |
| A lock outlives a crashed session | the TTL has not elapsed yet | `spec-lock.sh gc` after expiry, or `release --force` with the holder's agreement |
| Tests fail after a client upgrade | the hook API drifted | record mode B, fix the adapter, reinstall; never ship an untested adapter |

## 6. Never

- Never install or overwrite the global plugin directory without `--yes` / explicit consent.
- Never put a secret in a skill, a plugin directory, a chat message or a commit.
- Never run two context hooks deliberately without `--allow-duplicate` and a stated reason.
- Never "migrate" an instance by regenerating it.
- Never make the hook the only copy of the anchor.
