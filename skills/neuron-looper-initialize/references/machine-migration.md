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

Walk the machine checklist in `references/toolchain-probes.md` §3 by hand. Collect the FAIL /
WARN rows first, fix nothing yet. Probe the remote / API rows only when the
network path itself is in question (they cost time and can fail for proxy reasons that have
nothing to do with the migration).

### ① Workspace

Clone or check out the workspace; confirm `.vscode/skills`, the spec subdirectory for the
prefix, and the instruction file exist. Re-point the pointer file (`.active-spec` by default)
when the checkout moved — Stage 0 resolves the working spec through it.

### ② Credentials (presence only)

Copy the credentials file by hand, keep it out of version control, and confirm the probe sees
it. Never print values, never route it through chat, a skill directory, or a plugin.

### ③ Hook — the opencode-context bundle (OpenCode only)

The per-turn hook ships inside the `opencode-context` bundle (entry pack, compaction-recovery
reminder, `[checkpoint N]`, spec-lock renew / release). The standalone `hook-anchor` adapter and
`install-hook.sh` were retired on 2026-10-31. Mode A is a global plugin, so it needs the user's
consent (`references/harness-hooks.md` §3), and the anchor must stay readable from disk with or
without it. Other agents stay on mode B. OpenCode's built-in `/goal` and `/automation` cover
goals and session scheduling; skipping this bundle does not disable them.

After installing: **restart the client**, then record the mode and path
(`references/harness-hooks.md` §5). The bundle's own `node --test` is the gate; an observed
injection is a first-loop spot check. A plugin upgrade is a contract change: sync
`references/harness-hooks.md` §7, the checklist and the install/probe docs in the same pass.

### ③b Install the context hook (OpenCode only — probe first, ask before installing)

**Probe before this step, every time.** Detect the harness first (`references/harness-hooks.md`
§1) and probe its hook surface read-only (§2). Only an **OpenCode** machine with a `green` hook
probe may construct or install this bundle, and only with the user's explicit consent; the same
round runs the bundle's own `node --test`. On Codex, Gemini CLI or an unknown agent: do not install
this bundle and do not construct a plugin — record `opencode-context=skipped` (the user declined) or
`opencode-context=not applicable` (the harness cannot host it). A newer bundle version never justifies
building a plugin for an unproven hook surface.

Before asking, compare the global plugin directory with the bundle:

- If `~/.config/opencode/plugins/looper-context/` (Windows: `%USERPROFILE%\.config\opencode\plugins\looper-context\`) already matches `assets/opencode-context/`, the hook is installed; do not treat it as missing. Record `opencode-context=installed` and go to verify / record.
- If `looper-goal-cron/` is still present (or a `.off` copy is about to be re-enabled), say so: that leftover will inject twice and still register the retired goal / cron tools. Removing it and restarting OpenCode also stops any timers that plugin armed.

Missing (no matching `looper-context/` copy) → **ask the user**; never install on your own:

| Choice | Meaning | Effect |
|---|---|---|
| **install now** | copy the bundle into the plugin directory (steps below) | per-turn entry pack, compaction-recovery reminder, `[checkpoint N]`, and spec-lock renew / release become available |
| **skip** | the user does not need the hook on this machine | record `opencode-context=skipped`; the harness follows the text rules. Session loops still use the client's built-in scheduler |

Install by hand (no installer script): run `node --test` in
`<skills>/neuron-looper-harness/assets/opencode-context/` (green), delete
`~/.config/opencode/plugins/looper-goal-cron/` if it is present (Windows:
`%USERPROFILE%\.config\opencode\plugins\looper-goal-cron\`; do not re-enable a `.off`
copy — removing it and restarting also stops any timers that plugin armed), check that no
other plugin under the global plugin directory provides a per-turn context hook, copy the
directory to `~/.config/opencode/plugins/looper-context/` (Windows:
`%USERPROFILE%\.config\opencode\plugins\looper-context\`), restart. Verify = the
installed files match the source directory. Reinstalling under plugin id `opencode-context`
does not carry over 1.x `looper:active:` storage; checkpoint and compaction-recovery stay
disarmed until the milestone (or recovery) skill is invoked again. If an inbox status head
still lists a job id from the retired plugin and that id is not in the client's scheduler
list, warn — do not assume the job is gone.

Facts the install relies on, all load-bearing:

- **OpenCode only.** Other agents are out of scope by ruling; there is no Codex / Gemini branch.
- **The bundle is the per-turn hook.** It *replaces* the standalone anchor adapter — installing
  both injects twice per request, so check for another provider before copying.
- **One canonical copy, shared through the repo.** The bundle lives with the harness skill at
  `<skills>/neuron-looper-harness/assets/opencode-context/`, so a clone of the skills carries it. The installed copy under the client's global plugin
  directory is a deployment, not a second source: edit the canonical one and copy it again. A
  workspace copy at `<workspace>/.vscode/plugins/<plugin>/` also works as the source.
- **The bundle carries the advisory spec lock reader (v61).** The same plugin prefers the
  session's own lock, refuses another live session's claim (`spec-locked`) and releases on the
  session-end hook. The lock itself is written by a harness-independent CLI, so a Codex / Gemini
  machine gets the same claim discipline without a plugin.

### ③c Spec lock CLI (every harness, optional)

Only needed when several agent sessions may share one workspace; it needs Python 3.8+.

The advisory per-spec lock is a file plus a CLI, not a plugin feature: a harness without a hook
still acquires and releases through the same commands, and the OpenCode bundle reads what the CLI
wrote (it renews / releases its own session's claim, never creates one).

```bash
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py acquire <spec> [--ttl 1800] [--force]   # claim, renew, or take over
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py heartbeat <spec>                        # renew in place
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py release <spec>                          # normal close / session end
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py status [--prefix P] [--json]            # who holds what (expired included)
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py gc [--prefix P]                         # drop expired locks only
```

Owner: `--owner` > `NEURON_LOOPER_SESSION` > `OPENCODE_SESSION_ID` > `<host>:<pid>`. A lock lives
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
`Harness hook`, `Context`, `Toolchain` and a `Machine` line naming the host class and what was
carried by hand — never a secret value:

```
Machine      | <host label> | carried: credentials, plugin, pointer | probe=<clean|warn>
Harness hook | <agent> | <A|B|C> | <adapter path or none> | <green|red|unverified>
Context      | opencode-context=<installed|skipped|not applicable> | <bundle path or none> | <green|unverified>
Toolchain    | harness=<A|B|C>/<green|red> | remotion=<installed|missing>/<choice> | node=<ok|missing>
Lock         | spec-lock=<available|missing> | <claimed spec or none>
```

### ⑥ Upgrade the instances

Run this skill's upgrade mode for every prefix in use, auditing only the deltas newer than each
instance's stamp (`archive/versions.md`). Skeleton in, flesh untouched; sibling brainstorm and
testcase upgrade in the same pass. When re-probing or upgrading, replace any
`Goals | goal/cron=...` line in `references/repo-map.md` with `Context | opencode-context=...`.
Current `references/` supersede archived `goal-cron` / `looper-goal-cron` install rules; do not
follow `archive/` install paths. Reinstalling the hook under id `opencode-context` does not
carry over 1.x `looper:active:` storage; checkpoint and compaction-recovery stay disarmed
until the milestone (or recovery) skill is invoked again.

## 4. Green means

Green **for the record** is the bundle's own `node --test` plus a matching copy. The injection rows are first-loop spot
checks: a session that never runs the loop may legitimately show no injection, which is not a
defect.

| Check | Green |
|---|---|
| machine checklist | no `FAIL` row, every `WARN` recorded |
| opencode-context bundle | OpenCode with a green probe: the installed files match `assets/opencode-context/` and its `node --test` was green, **or** `opencode-context=skipped` was the user's explicit choice *(ask first)*; any other harness: `opencode-context=not applicable`, nothing installed |
| spec lock (optional) | `python3 neuron-looper-harness/scripts/spec-lock.test.py` passes; `status` shows this session's claim (or no lock is expected); skipped in a single-session workspace or without Python 3.8+ |
| construction-state spec | entry pack **and** `[checkpoint N]` appear after the threshold *(spot check)* |
| discussion-state spec | entry pack only, checkpoint held back by design *(spot check)* |
| workspace without a pointer | nothing injected, request completes normally *(spot check)* |
| another session's live lock | no pack, one `spec-locked` hint naming the holder *(spot check)* |
| anchor on disk | the status head and slice card are readable without the hook |

## 5. Triage

| Symptom | Cause | Fix |
|---|---|---|
| Nothing injected after a successful install | the client was not restarted | restart, then re-check in a new session |
| Two packs per request | two providers (this adapter plus another plugin) | keep one; compare the keeper with its source |
| Checkpoint never appears | spec status is not a construction state, or `checkpointEvery` is `0` | expected for discussion; raise from `0` deliberately |
| Pack injected but empty/partial | pointer missing or unresolvable, or `sections` do not match the spec headings | fix the pointer; set `--sections` |
| Another hook provider is present | the standalone anchor adapter or another plugin | keep one provider: remove the other, restart, then copy the bundle |
| Entry pack missing in one session only | another live session holds that spec's advisory lock | `python3 <skills>/neuron-looper-harness/scripts/spec-lock.py status`; wait for the TTL or agree on `--force`, never delete the file silently |
| A lock outlives a crashed session | the TTL has not elapsed yet | `python3 <skills>/neuron-looper-harness/scripts/spec-lock.py gc` after expiry, or `release --force` with the holder's agreement |
| Tests fail after a client upgrade | the hook API drifted | record mode B, fix the adapter, reinstall; never ship an untested adapter |

## 6. Never

- Never install or overwrite the global plugin directory without explicit consent.
- Never put a secret in a skill, a plugin directory, a chat message or a commit.
- Never run two context hooks deliberately without a stated reason.
- Never "migrate" an instance by regenerating it.
- Never make the hook the only copy of the anchor.
