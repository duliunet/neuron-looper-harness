# Workspace git sweep at state exits

> neuron-looper-harness reference. **Read when**: leaving the discussion lane (start building / shelve), leaving the harness (Gate 2 handoff, Verdict-only stop, close), or emitting any status flow.
> `SKILL.md` keeps the one-line rule; this file holds the scan contract, the command and the report shape.

## 1. Why this exists

A state exit is exactly when work scatters: the current repository looks committed while a sibling frontend, a docs repository, a builder repository or a nested repository still holds uncommitted or unpushed work. A plain `git status` in the current directory answers for one repository only, so the user discovers the rest after the session is gone.

This sweep answers for the whole workspace: every git repository at or below the workspace root, **at least three nested levels deep**, with branch, HEAD, and whether the repository is committed and pushed. It is read-only evidence, not a cleanup pass.

## 2. When — two mandatory exits, plus every status flow

| Moment | Report |
|---|---|
| Discussion lane exit: the user picked **start building** or **shelve** | The handoff report carries the Git block. **keep discussing does not exit**; no sweep. |
| Harness exit: Gate 2 hands control to engineering, a Verdict-only stop, or close | The status flow opens with the Git block. |
| Any other status flow (design / build / test / deployment exit, "where are we") | The Git block is block ④; run the same sweep. |

**Recommended timing, and why**: keep the two exits the user named, but attach the sweep to the existing status flow instead of inventing a separate report. The status flow is already the one screen the user reads at every exit, so one fixed block adds no new ceremony and keeps the evidence identical at SHIP. A separate "git report" would either duplicate the status flow or be skipped when the model is in a hurry.

## 3. Scan contract — at least three nested levels

- **Scan root**: the script's first argument; otherwise the parent of the current repository's top level (`git rev-parse --show-toplevel`, the usual `workspace/<repo>` layout); otherwise `$PWD`. Pass the workspace root explicitly when the current repository is a worktree outside it.
- **Depth**: `find -maxdepth 4`. The root repository sits at level 0; a repository at nested level 3 has its `.git` at depth 4 and is included. Anything deeper is out of contract.
- **Current repository is always included** when the scan root is its parent.
- **Pruned**: `node_modules`, `vendor`, `.venv`, `.cache`, `__pycache__`, `dist`, `out`, `target`. A repository hidden inside one of those is not reported.
- **Read-only**: no fetch, no commit, no push, no worktree mutation; `GIT_OPTIONAL_LOCKS=0` keeps `status` from refreshing the index.
- Nested repositories that are not submodules make their parent look dirty (untracked directory). That is a true status, not a scan bug.

## 4. Run

If skills are not installed at the default location (e.g. a repo-local `.agent/skills` symlink), set `SKILLS` first.

```bash
# usual case: current repo is workspace/<repo>
bash "${SKILLS:-$HOME/.config/opencode/skills}"/neuron-looper-harness/scripts/git-report.sh

# explicit workspace root (worktree elsewhere, or unclear)
bash "${SKILLS:-$HOME/.config/opencode/skills}"/neuron-looper-harness/scripts/git-report.sh /path/to/workspace
```

If the skills directory lives elsewhere, run `scripts/git-report.sh` next to this reference.

One repository only: `scripts/gitfacts.sh state <repo>` prints the same row (branch · HEAD · dirty · unpushed · upstream; add `--remote` to probe `origin`). Both are read-only and print a `SKIP` line (exit 0) when git or the repository is missing.

## 5. Report shape

Always state the scan root, the depth, the repository count and the totals. Then one row per repository, in the user's language:

```markdown
Git（扫描根 <workspace> · 深度 3 · 8 个仓库）
| 仓库 | 分支 | HEAD | 已提交 | 已推送 |
|---|---|---|---|---|
| app | feature/login | 2f3a1b | 3 | 3 |
| docs | main | 1a2b3c | 2（+2 待提交文件） | 1（+1 待推提交） |
| tools | main | 4ad8c90 | 0 | 无上游 |
...
合计：本轮 5 个提交 · 已推送 4 个 · 1 个仓库有待提交 · 1 个仓库有待推送 · 1 个无上游
```

Rules:

- `已提交` = commits **this session** produced in that repository (`scripts/gitfacts.sh since <session start> <repo>`; equivalent without the script: `git log --since=<session start> --oneline | wc -l`); append `（+N 待提交文件）` when the working tree is dirty. `已推送` = how many of those commits are already on upstream; append `（+N 待推提交）` when some are not. `-` in the script output means **no upstream** — say "无上游", never an implicit zero. No session start recorded → use the previous status flow's HEAD as the baseline; if neither exists, say "未记录起点" and report only the pending counts — never present them as "0 commits".
- `?` means the git command failed; report the repository as unreadable and do not guess.
- More than ~12 repositories: show the dirty / unpushed rows plus `其余 N 个仓库全干净`; totals stay.
- All clean: still show the block (the table or a one-line `Git: N 个仓库全干净 · 扫描 3 级`). The count is the proof that the sweep happened; never silently omit it.
- Plain words, one screen. Detailed diffs stay out; the user can ask for a repository.

## 6. Reading the result

- **Dirty in a repository this session touched** → unfinished work; commit and push before the exit (the existing "whoever produced it commits and pushes it before reporting" rule).
- **Dirty in an unrelated repository** → report it, do not commit, revert or clean it. Other sessions and the user own that work.
- **Unpushed in a repository this session touched** → push before the exit. Unpushed elsewhere → report only.
- **No upstream** → report it; a repository that cannot push is a fact the user may want to fix, not a zero.
- **Drift beyond dirty/unpushed** — also name the docs repo's untracked count, `git worktree list` entries marked prunable, and main checkouts not on their default dev branch; each becomes a `⏳` claim/backfill row, never deleted or pruned in the sweep.
- The sweep never changes state by itself: no `git add`, no `git restore`, no stash, no branch switch.
