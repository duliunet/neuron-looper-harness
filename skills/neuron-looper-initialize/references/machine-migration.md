# New-machine migration

> Read for a fresh clone, reinstall or second machine. See `references/toolchain-probes.md` for the inventory.

## 1. What "migrated" means

Three signals, in this order:

1. the machine probe is clean (or warn-only, with every warning written down);
2. the workspace anchor resolves and the required genome passes alignment,
3. every instance in use is upgraded to the skill's current skeleton version.

Migration is not generation. An instance carries case law that cannot be rebuilt, so a new
machine runs **upgrade mode** for each instance; regenerating over one destroys the only thing
worth keeping.

## 2. Asset classes

| Class | What it contains | How it moves | Never |
|---|---|---|---|
| **Tracked** | skill directories, specs and notes, the instruction file, a prototype project's manifest and lockfile | clone / checkout | — |
| **Machine-local, untracked** | credentials, local pointers, installed dependencies | transfer with consent | commit or expose secrets |
| **Rebuildable** | the PM's companion skill family, node dependencies, a headless browser for rendering | official install command, once per machine | "copy it over" from another machine's cache |

Verify machine-local prerequisites separately after cloning.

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

### ③ Resolve workspace anchors

Follow `references/harness-hooks.md` and verify the working spec and genome directly.

### Optional spec lock CLI

Only needed when several agent sessions may share one workspace; it needs Python 3.8+.

Set a stable owner for all commands. Never force a takeover without explicit permission.

```bash
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py acquire <spec> [--ttl 1800] [--force]   # claim, renew, or take over
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py heartbeat <spec>                        # renew in place
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py release <spec>                          # normal close / session end
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py status [--prefix P] [--json]            # who holds what (expired included)
python3 <skills>/neuron-looper-harness/scripts/spec-lock.py gc [--prefix P]                         # drop expired locks only
```

Use `--owner` or `NEURON_LOOPER_SESSION` consistently. A lock lives
at `<spec-dir>/.spec-locks/<spec-stem>.json` and is gitignored; it never blocks reading or
editing the spec. Acquire at Stage 0, release at close / wrap; an abnormal end is covered by the
TTL and `gc`. Never delete another session's live lock.

### ④ Companion capabilities

Follow `references/toolchain-probes.md` §2: the PM's still-rendering skill family is judged by
the skills list the agent actually receives, and the prototype project is rebuilt with its own
package manager. Ask before installing; a missing family degrades the prototype to an
ASCII wireframe, it does not block the loop.

### ⑤ Record the machine

One line per group in the instance's `references/repo-map.md` (create the file when absent).
Record capability results and transferred asset types without secret values.

```
Machine      | <host label> | carried: credentials, pointer | probe=<clean|warn>
Toolchain    | anchor=<resolved|missing> | remotion=<installed|missing>/<choice> | node=<ok|missing>
Lock         | spec-lock=<available|missing> | <claimed spec or none>
```

### ⑥ Upgrade the instances

Run this skill's upgrade mode for every prefix in use, auditing only the deltas newer than each
instance's stamp (`docs/archive/neuron-looper/initialize-archive/versions.md`). Skeleton in, flesh untouched; sibling brainstorm and
testcase upgrade in the same pass.

## 4. Green means

| Check | Green |
|---|---|
| machine checklist | no `FAIL` row, every `WARN` recorded |
| required inputs | working spec and genome resolved, alignment OK |
| spec lock (optional) | `python3 neuron-looper-harness/scripts/spec-lock.test.py` passes; `status` shows this session's claim (or no lock is expected); skipped in a single-session workspace or without Python 3.8+ |
| anchor on disk | status head, pending decisions and slice card are readable |

## 5. Triage

| Symptom | Cause | Fix |
|---|---|---|
| Missing state | unresolved pointer or missing section | verify the active project and spec path, restore required sections before proceeding |
| A lock outlives a crashed session | the TTL has not elapsed yet | `python3 <skills>/neuron-looper-harness/scripts/spec-lock.py gc` after expiry, or `release --force` with the holder's agreement |

## 6. Never

- Never change global configuration without explicit consent.
- Never put a secret in a skill, a plugin directory, a chat message or a commit.
- Never "migrate" an instance by regenerating it.
- Keep the working spec on disk as the source of truth.
