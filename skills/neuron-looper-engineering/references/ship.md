# Stage 4 — SHIP

> neuron-looper-engineering reference. **Read when**: the core loop exited green and clean; read together with `anti-patterns.md` (its git-chain traps bite exactly here)
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Stage 4 — SHIP

Once the core loop exits green and clean, ship it — autonomously, no approval
pause.

**Pre-ship checks, by change type.** Each project registers its concrete commands in
its own skills (`<prefix>-frame-test` for backend / schema, `<prefix>-frontend` for
UI) — this loop only fixes *which kinds* must run. Before committing, run every one
that the change touched:

| Change touched… | Must run before commit |
|---|---|
| code, scripts or config unless an ordinary user skip is recorded | the Stage-3 review artifact exists (`runs/<date>-<slice>/review.md` or the spec's `## Code review`) — absent means the review did not happen; **do not commit**. Its latest review receipt's reviewed head must equal the head being committed (or differ only by its own 建议 items recorded in `post-review` with tests rerun green), else re-review the increment first (brief: `references/review-brief.md`) |
| uncertain change or core back-end algorithm (concurrency · protocol/EOF/session lifecycle · data integrity · retry/timeout state machine · framework substrate) | round 1 is a fresh-session review (`fresh: yes`, neutral brief) and, if it raised 必改 / 应修, round 2 is the main thread's `fresh: main-confirm` receipt closing each one (`references/review-brief.md` § Fresh-session final review); no third reviewer round; a resumed reviewer does not clear commit/push |
| any code | the project's pre-commit check (format / lint / type-check / unit tests) |
| any code or spec text | the wording scan on the slice diff + spec (`neuron-looper-harness/references/wording.md` §3), rewritten to zero; result line goes into the construction report |
| frontend | the production build **and** its authorized test deployment with URL and screenshot verification. Production requires explicit approval |
| schema / table structure | migration generation + apply, against a copy of real data when available |
| existing stored data (move / repair / backfill) | the data-migration step after the schema change, then a count check that nothing was lost |
| externally visible contract (endpoint, protocol, persisted format) | the contract / compatibility check named in principle 10 |

A project skill that has no registered command for a row it needs is a gap: write the
command into that skill during Stage 5, don't improvise it silently each round.

**Package gate.** Core algorithms, framework base and uncertain changes require a fresh-session independent review before version bump, package build, upload or hot deployment. If asked early, report `未评审` and complete the review. No waiver. Escalate findings to the user before acting, including in auto mode.

**Change report.** After verification, required reviews and green tests, report the change and commit and push autonomously without a separate approval pause. Framework core changes, going live or production deployment, and destructive Git operations require explicit user approval before acting. Respect explicit user restrictions on delivery. Keep the report in the spec before committing and present it according to the current gear.
The report has exactly these five parts:

```
改动汇报 S<n>
1. 改动: <item> — <why, one line>   (one line per changed item)
2. git diff --stat:
   <output pasted verbatim, not summarised>
3. 关键 diff: <only the logic-changing hunks> — <why these are the key ones>
4. 测试: build <cmd → result> · vet <cmd → result> · unit <cmd → result>
   · frontend build <cmd → result>   (only when the frontend changed)
5. status: <verification and review receipts · intended commit and push scope>
```

- Test output is from this turn; a step that could not run gets `✗ <reason>`, never silence.
- Copy the report into the slice record in the spec (heading or line `改动汇报 S<n>`), so the closing check can match it.
- A rejection or change request sends the slice back to the core loop; the next attempt gets a fresh report.

1. **.gitignore check** — Before staging, verify build artifacts, binaries,
   secrets, and local config aren't about to be committed. If something obviously
   shouldn't be tracked and isn't ignored, add it to `.gitignore` first.
2. **commit** — Stage the intended changes and commit with a message that follows
   this environment's conventions (message format, branch policy, required
   trailers — check `git log` and project rules). Commit the work, nothing
   incidental. If the change is user-facing, consider running the project's
   changelog skill to update the version log first.
3. **push** — check `git log --oneline @{u}..HEAD` first. Separate unrelated commits and never silently push them (harness `git-report.md` §6). Push the verified batch without another prompt. Legacy `auto_push` settings cannot authorize red lines or create a routine approval step.
   Check branch / upstream first with `git -C <repo> status -sb`
   (read-only); skip if there is no remote or upstream — this does not block the following steps.
3b. **open the MR when a forge is bound** — a pushed branch nobody can find is not shipped.
   - Detect binding, never assume it: the remote points at a GitLab host **and** a token is reachable (environment, the project's env file, or the credential file the project's GitLab skill names). Host and token both come from configuration — never hardcode either.
   - Open exactly one MR from the pushed branch to the repo's integration branch. The description states **problem · change · verification (commands and results) · unverified**; when the round came from an issue, link it.
   - Post the MR URL where the work is reported (issue comment, spec, or the construction report).
   - Never merge it. Opening is automation; merging is the reviewer's decision.
   - If creation fails (no token, no permission, protected target, API error), report the exact reason together with the branch name. A failed MR is not a ship failure, and blind retries are not the fix.
4. **aggregate review** (ordinary changes only, core follows the two-round cap) (brief: `references/review-brief.md`; skipped only for slices the user skipped, `references/review-brief.md` § Skipping review) — run the `references/code-review-fallback.md`
   checklist **once more across ALL of the loop's commits at once**. You may run it
   yourself or hand it to a review subagent (the main thread verifies every
   finding). That cross-commit scope plus the "last look ever" mindset is what the
   aggregate pass exists for: it catches cross-commit duplication and "not
   blocking, merely inelegant" findings that per-round reviews filter out
   (measured in one loop: per-round reviews raised almost no findings; the aggregate pass caught the rest). Each
   finding takes the usual three routes (fix / knowingly not fixing + reason / log
   as debt); "fix" means one more short core loop (patch → test → follow-up commit
   → push). No PR, remote or forge is needed — it reviews the local commits.

If ship steps 1-2 fail (a pre-commit hook rejects), don't force past it — report
what blocked you and what you tried. A failed push or a missing remote **is not a
ship failure**: the commit exists locally, so step 4 still runs (it reviews the
local commit); just note in the report that nothing was pushed. If step 4 itself
errors, record that and continue to Stage 5.

**The shared-file-with-user-WIP trap (hit for real)**: a file the
user is actively editing in their IDE may be the same file this round touches.
When that happens: (a) `git stash push <that file>` will stash the user's
uncommitted edits along with yours, and a failed pop loses them — `cp` the whole
file to the scratchpad as a backup before doing any isolation check; (b) to prove
"the red test isn't mine", rebuild from the **HEAD version with only your own
hunks replayed** and run the full suite (green means you're clear) rather than
stashing back and forth; (c) when the user's WIP is what turns the tests red,
don't fix it and don't commit it — that's their work. Stage only your own files
and leave the ship decision to them.

**Reliable recipe for committing only your own hunks from a mixed file** (used
for real, two commits, zero incidents): when this round's change
must land inside a user-WIP file (e.g. appending an entry to `<shared-file>`), don't
use `git add -p` (interactive is unavailable) and don't touch stash. Instead:
① `git show HEAD:<file>` to get the baseline → ② **replay your own edits** using
exactly the same anchor strings as in the working tree (have the script assert
each anchor matches `count == 1`, and FATAL immediately if an anchor isn't
unique) → ③ write it into the index with `git hash-object -w` plus
`git update-index --cacheinfo 100644,<hash>,<path>` → ④ `git add` the clean files
normally → ⑤ **verify the index tree is self-consistent before committing**:
export it with `git checkout-index --prefix=<tmpdir>/ -a`, symlink the
dependencies (sibling checkouts, `node_modules`), and actually run the project's
build / type-check commands —
the index version does not contain the user's WIP, so a green working tree does
not imply a green index (your code may have accidentally referenced a symbol that
only exists in their WIP). After committing, `git diff <file>` should show exactly
the user's hunks and nothing else — a free verification.
