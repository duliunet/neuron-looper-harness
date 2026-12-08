# Workspace layout — `.vscode` store points

> **Read when**: creating a spec / evidence dir / archive move · unsure where a file belongs · editing this family's path rules · a second `runs/` under `docs/` appears.

Relative to `<workspace>/.vscode/` unless noted. Paths are harness constraints; do not invent a parallel root.

## Canonical map

| Path | Holds | Who writes | Lifecycle |
|---|---|---|---|
| `docs/<prefix>/` | In-flight specs (`spec-*.md`), discussion notes, `👀-batch-regression.md`, project-local diagrams under this prefix | chairman / any agent on that prefix | Live; Stage 0 finds 在办 here |
| `docs/<prefix>/archive/` | Specs that are `已收口` **and** whole-file grep shows no open `⏳` | archive action only | Read-only after move |
| `runs/<prefix>/<date>-<topic>/` | Hard-to-regenerate evidence (logs, verdicts, screenshots, handoff briefs) + input fingerprint | whoever produced it — commit/push before report | Permanent; sibling of `docs/`, never nested under `docs/` |
| `docs/worktrees.md` | Worktree ledger: one row per worktree (path · branch · purpose · spec · owner · created · cleanup) | whoever creates a worktree | Live; rows are closed, never deleted (`references/worktree-lifecycle.md`) |
| `skills/` | Looper + project skills | skill authors (human / initialize) | Methodology, not run evidence |
| `$HOME/tmp/<purpose>/<session8>` | Regenerable scratch: build trees, smoke topologies, `TMPDIR`, browser profiles, caches | any agent (stated in every task brief) | Disposable; **not** an archive root; delete only what this session owns |
| `<code-repo>/docs/architecture/` | Module architecture notes (reconciled) | grounding / doc-cadence | Lives in the **code** repo, not under `.vscode` |

Optional override: `looper-project.batch_regression` may relocate only the batch ledger; it does not move specs or `runs/`.

## Worktrees and scratch

A worktree is isolation, not a workspace: use it only for concurrent editors, an A/B baseline or a clean review tree, and register it in `.vscode/docs/worktrees.md` before `git worktree add`. At every exit run `scripts/workspace-hygiene.py` and report the findings; removal is a human/owner decision (full procedure: `references/worktree-lifecycle.md`). Scratch directories carry the owner suffix (`$HOME/tmp/<purpose>/<session8>`) so a sweep can tell what is disposable and what belongs to another session.

## Spec naming (under `docs/<prefix>/`)

| Pattern | Use |
|---|---|
| `spec-YYYY-MM-DD-<topic>.md` | Normal goal / slice work (default create path) |
| `framework-gate-*.md` | Framework-substrate gate records for this prefix |
| `diag-*.md` | Diagnosis-only tracks (no construction plan required) |
| `👀-batch-regression.md` | Project human/device regression ledger (`references/batch-regression.md`) |

Do not park in-flight work under `archive/`. Do not use chat history as the store.

## Archive vs wrap-up vs close

| User words | Action | Spec location |
|---|---|---|
| 收一下 / wrap up / new session | Consolidate + handoff; stay in flight | stays in `docs/<prefix>/` |
| 收口 / close (done-criteria met) | `▶ 结论记录` + status `已收口` | still in `docs/<prefix>/` until archive |
| 归档 / archive | Move to `docs/<prefix>/archive/` only if `已收口` and no open `⏳` | `archive/` thereafter read-only |

Full cadence: `references/doc-cadence.md` §2b.

## Evidence binning

| Kind | Example | Goes to |
|---|---|---|
| Not regenerable (≤ threshold) | run logs, measured verdicts, handoff briefs, small screenshots | `runs/<prefix>/<date>-<topic>/` — **commit** |
| Not regenerable (oversize / always-large) | >`evidence_max_mb` (default 5) per file; `*.dmp` / `core*` / `*.pcap` / archives / installers·binaries | same dir, **gitignore** + row in that dir's `MANIFEST.md` (`name · size · sha1 · how produced/regenerate`) — body not committed |
| Regenerable | library copies, rebuildable intermediates, nightly binaries | `$HOME/tmp/<purpose>/<session8>` only |
| Spec control state | status head, decisions, gate cards | the working spec under `docs/<prefix>/` |

Rules: one evidence root (`runs/` beside `docs/`); fingerprint inputs next to logs; producer commits+pushes (committed files + `MANIFEST.md`) before reporting. Full text: iron-rules 「Hard-to-regenerate evidence」 §4–§5.

## Out of harness scope (do not invent rules)

These may exist on disk; harness does **not** route work into them:

- `0_documents/`, `1_plan/` — legacy / human notes
- Top-level `docs/archive/` (no `<prefix>`) — prefer `docs/<prefix>/archive/`
- Legacy `runs_*` timestamp dirs at `runs/` root — do not create new ones; new evidence uses `runs/<prefix>/<date>-<topic>/`
- Nested `docs/**/runs/` — **forbidden** for new writes. **Migration** (one-time, when touched): move to sibling `runs/<prefix>/<same subpath>`; leave a short `README.md` pointer in the old nested path naming the new location; do not keep writing into the nested tree
- Legacy tracked files > `evidence_max_mb` and undated `runs/<prefix>/<topic>/` dirs — **backfill** (one-time, via a `⏳` row, when touched or flagged by the git sweep): `MANIFEST.md` row + `git rm --cached` + gitignore; rename to `<first-commit-date>-<topic>`; never rewrite history

## Quick self-check

- [ ] New spec path = `docs/<prefix>/spec-….md` (not under skills or runs)
- [ ] New evidence path = `runs/<prefix>/…` (not under docs, not `$HOME/tmp` for permanent logs)
- [ ] Scratch / build = `$HOME/tmp/<purpose>/<session8>` (and `/tmp` avoided when tmpfs)
- [ ] Archive move only after `已收口` + no `⏳`
- [ ] No second evidence root created this turn
- [ ] Oversize / always-large evidence listed in `MANIFEST.md` and gitignored (not stuffed into the commit)
