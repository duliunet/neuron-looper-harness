# Worktree and scratch lifecycle — register, sweep, report, never auto-delete

> **Read when**: creating or removing a git worktree · closing a slice, session or handoff · the workspace feels cluttered · several `$HOME/tmp` directories have accumulated.

A worktree is isolation, not a workspace. Left unmanaged it becomes an invisible second checkout with its own branch, uncommitted edits and build output, and nobody can tell afterwards whether it still matters. The ledger and the sweep make ownership and lifecycle explicit; deletion stays a human decision.

## 1 Default: no worktree

Use a worktree only when one of these is true:

- two agents edit the same repository at the same time (one unit, one worktree);
- an A/B baseline has to run on two revisions concurrently;
- a reviewer needs a clean tree while the main checkout holds someone else's work.

Ordinary slices, builds, smoke topologies and scratch runs stay in the main checkout or `$HOME/tmp/<purpose>/<session8>`. "I might need isolation later" is not a reason.

## 2 The ledger

Workspace-level file `.vscode/docs/worktrees.md` (create it with the first worktree). One row per worktree:

```markdown
| path | branch | purpose | spec | owner | created | cleanup |
|---|---|---|---|---|---|---|
| /abs/path/wt/demo-s3 | demo/s3 | A/B baseline for S3 | spec-....md | ses_… | 2026-01-01 | open |
```

Rules:

- **Register before `git worktree add`** — an unregistered worktree is invisible to the next session.
- One row per path; never two rows for one checkout.
- On handoff, update `owner`; never leave a stale session id.
- **Never delete a row.** Set `cleanup` to `closed (<date>)` when the worktree is gone, so history stays readable.
- A worktree whose row is absent becomes a `⏳` row, not a silent deletion.

## 3 Scratch directories

Every regenerable temp directory goes to `$HOME/tmp/<purpose>/<session8>/`, where `purpose` names the work and `session8` is the first eight characters of the session id. Never write to `/tmp` when it is tmpfs (`findmnt -no FSTYPE /tmp` prints `tmpfs`). Do not delete directories owned by another session: list them (size · last modified · owner) and let the user decide.

## 4 Sweep at every exit

At a slice exit, a close, a wrap-up or a handoff, run the read-only helper:

```bash
python3 <skills>/neuron-looper-harness/scripts/workspace-hygiene.py --workspace <workspace> [--session <id>] [--depth 3]
```

It prints, per repository: every worktree with its branch, dirty state and ledger status (`registered` / `unregistered` / `stale`), then up to the 40 oldest `$HOME/tmp` directories with size, mtime and owner (`showing N of M` when there are more). It changes nothing. `--depth` bounds the repository scan (default 3 levels); with no session id the report falls back to the ledger row and the directory mtime — never to a host:pid guess.

**When the script cannot run** (no Python, a broken checkout), do the same by hand and say so in the exit report:

1. Worktrees per repo: `git -C <repo> worktree list --porcelain` (the first block is the main checkout).
2. Dirty state: `git -C <worktree> status --porcelain` (non-empty = dirty).
3. Ledger diff: list the first column of `.vscode/docs/worktrees.md` and compare it with the paths from step 1; an absent path is `unregistered`, a ledger path with no live worktree is `stale` (skip `cleanup: closed` rows).
4. Scratch: `stat -c '%y %s %n' "$HOME"/tmp/*` (Linux), `ls -lT "$HOME"/tmp` (macOS), `Get-ChildItem $HOME\tmp | Select-Object Name, LastWriteTime` (Windows PowerShell); compare the directory name with the session id.

Turn the result into the exit report:

| Finding | Action |
|---|---|
| Worktree `registered`, clean, branch merged | a removal **candidate** — list it; the owner or the user removes it |
| Worktree dirty or branch unmerged | report it; ask; never stash, reset or remove someone else's work |
| Worktree `unregistered` | a `⏳` row naming path · branch · likely owner |
| Worktree `stale` (path missing / prunable) | report it; the owner runs `git worktree prune` after confirming |
| `$HOME/tmp` dir owned by this session | a deletion candidate; ask or delete only after confirming it is regenerable |
| Temp dir owned by another session | report only |
| Ledger row `open` for a missing path | set `cleanup: closed (<date>)` |

**Report, never auto-delete.** A clean merged worktree is still only a candidate: the user's decision (or the owning session's) closes it. This is deliberate — a sweep that deletes on its own eventually deletes the one worktree holding an uncommitted experiment.

## 5 Removal procedure (owner or user confirmed)

1. `git -C <repo> worktree remove <path>` — refuses a dirty tree by design.
2. Delete the branch only after merge: `git -C <repo> branch -d <branch>`; unmerged → ask.
3. Set the ledger row `cleanup: closed (<date>)`.
4. Re-run the sweep; the closed row stays, the worktree line disappears.

## 6 Handoff

A new session reads `.vscode/docs/worktrees.md` before its first edit and carries every `open` row plus every `unregistered`/`dirty` finding into the handoff card. The ledger, not memory, is the inventory.
