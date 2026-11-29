# Anti-patterns

> neuron-looper-engineering reference. **Read when**: before the first code-review pass of the session and before SHIP
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Anti-patterns

- **Hand-rolling outside the framework.** Any RPC/plugin/behavior-tree/comm code
  that bypasses the project's substrate conventions is wrong even if it "works" —
  it won't fit the framework's lifecycle, message protocol, or test path. This holds
  in every layer: a product-level boundary still obeys the substrate's rules.
- **Skipping the framework layer.** Routing a substrate task (base class / task /
  comm / RPC) only to a business skill and missing the governing framework skill.
  Substrate work always loads the framework layer too.
- **Assuming green.** "Looks correct so tests should pass" is not a green gate.
  Run the real project test command and read the output.
- **Skipping the spec or blowing past 1000 chars.** The cap is the discipline.
- **Skipping code-review.** The review pass each round is the quality gate — a
  quick self-read is not a substitute. If `/code-review` is unavailable, the
  fallback checklist still runs; "the command wasn't there" is not an excuse to
  skip the gate.
- **Reviewing only the desktop viewport.** A frontend diff that passes at a wide
  window but clips a long string, scrolls horizontally, or lets cards overlap at
  360–414 px is not reviewed. Mobile adaptation is a blocking dimension, not a
  polish pass.
- **Calling a performance review "looks fine".** Without naming the hot path, the
  complexity, the allocation or the query count, there was no performance review.
- **Treating "I found findings" as "the review is done".** Review is a
  convergence loop, not "hand in a list and call it homework". Every finding must
  complete one of the three routes — fix / explicitly not fixing with a reason /
  log as debt — and choosing "fix" means actually running an IMPLEMENT plus
  another review pass with no new findings. **Be especially wary of the phrase
  "nothing blocking"** — it gets used as an exit excuse when, in fact, any fixable
  item among the findings means the review has not converged.
- **Fat rounds.** Bundling many changes then testing once destroys the blast-
  radius advantage the loop exists to give you.
- **Speculative abstraction / adding a compatibility layer along the way.**
  Building an interface, config, or factory for a requirement that doesn't exist
  yet, or wrapping an old path that should have been deleted in a "just in case"
  flag — violates principles 1 and 10. The former is pure liability; for the
  latter, the next round rarely comes back to delete it. When an exception
  genuinely applies (published API / persisted format / consumer outside the
  repo), **state it explicitly** rather than adding it silently.
- **Rolling your own without checking.** Asserting that "the framework or an
  existing dependency probably lacks this" without grepping and reading the docs,
  and adding a redundant package or a hand-rolled parallel implementation as a
  result — violates principle 7. That is a defect, not an oversight.
- **Treating `TODO: fix properly later` as the plan.** Violates principles 1 and 8.
  Build the right design now when it's known; when it genuinely isn't, ask via
  "When to pause" instead of quietly dropping in a placeholder and calling it
  delivered.
- **Shipping a half-migrated state.** Leaving the system in a non-functional
  intermediate state in order to make progress — violates principle 9. The
  product should be alive at the end of every layer, and every intermediate
  commit should be shippable.
- **Flailing on red.** Re-trying variations of the same fix without a new
  hypothesis. After a couple of failed attempts, change your model or pause.
- **Silent scope creep.** "Fixing" adjacent code you weren't asked to touch adds
  risk to every round and noise to the commit. Stay inside the slice.
- **Distilling noise.** Dumping "what the code does" or a round-by-round diary
  into any of the four distill targets bloats the skill without teaching
  anything. Capture only the non-obvious lesson, or write "no new lessons this
  round" and move on.
- **Wrong distill tier.** Putting module-specific detail into `<prefix>-frame`
  (whole-repo) or a cross-module rule into `<prefix>-frame-<module>`. Cross-module or
  framework-wide → whole-repo; everything else → module.
- **Running `git reset` / `git checkout` in a chained command after a `cd` that
  may not have happened.** A `cd <other repo> && ...` that fails (or a `&&` chain
  whose earlier step aborts) leaves the shell in the *previous* repo, and a
  trailing `git reset --keep origin/main` then rewrites that repo instead (hit
  for real: a product repo's dev branch was reset to the remote main, hundreds of
  commits back; recovered from the remote). Address every git call in a multi-repo chain
  with `git -C <abs path>`, never rely on the shell's cwd.
- **Creating a "new" file with `cat >` / `tee` / heredoc redirection.** A same-named
  file may already exist, and the shell overwrites it silently (hit for real: a
  `cat >` replaced an existing test file that held three regression tests; the full suite stayed green because those tests simply
  no longer existed). Create new files with the Write tool (it refuses to overwrite
  an unread file) or guard with `[ -e f ] && exit 1`; before committing, check that
  `git status` shows `??` for every file you believe is new, not `M`.
- **Chaining `git add` and `git commit` with `;`, then pushing unseen.** If `add`
  fails (a path that `git mv` already moved away, a typo), git aborts the *whole*
  add, but `;` lets `commit` run anyway on whatever was staged before — and `push`
  ships it (hit for real: only a rename landed, file contents and
  importers did not, remote tests stopped compiling until a follow-up commit). Join
  add → commit → push with `&&`, and read `git show --stat HEAD` before pushing:
  the file list must match what you meant to ship.
- **Killing your own shell mid-chain.** `pkill -f "<pattern>"` or `kill $(pgrep -f
  "<pattern>")` inside a Bash call whose own command line contains `<pattern>` kills
  the shell itself (exit 144) and every later step in that chain — commit, push,
  write-back — is silently skipped while looking like a transient error. Use a
  pattern that cannot appear in your own command line (`node.*vite`), or list pids
  with `pgrep -fa` first; after any 144, check `git log` / artifacts before re-running.
- **Another session committing to the same working tree.** A version-log script
  asserted on the old version constant, failed because a parallel session had already
  bumped it, yet commit/push on the next line still ran and shipped a commit whose
  title did not match its content. Before touching the version, `git
  fetch` and check HEAD == origin/dev; run script → commit → push as one `&&` chain.
- **Commit ids in reports come from command output, never memory.** A slice report
  once quoted an id that did not exist; copy it from `git log -1`.


## Failure-path diagnosis and lifecycle gates (2026-11-15)

- **Fix the path the failure actually takes.** Before choosing a mechanism (backpressure, drop, replay), prove which path the failing frames/requests use and whether a consumer still exists. A mechanism aimed at a "slow consumer" does nothing when the frames are simply unconsumed; a filter added for one bug can exempt exactly the frames under investigation.
- **Declare the direction of every gate.** A lifecycle "close the channel" check has an inbound and an outbound side: inbound may drop terminal frames for sessions already declared dead; outbound must never drop terminal notifications this node originates — dropping the outbound side recreates the orphan it was meant to prevent.
- **Replay/resend only on generation change.** A retry that fires on every heartbeat re-sends normal closures and manufactures orphans at the peer; fire once when the peer re-registers/reconnects, then delete the pending entry. Keep a TTL and a hard cap for peers that never return.
- **Reclaim that depends on idleness can be starved by the producer.** If reclamation keys on "no writes for N minutes", verify the producer cannot refresh that stamp on every frame; otherwise the real fix is lifecycle (stop the producer), not a shorter timeout.
- **Guard shared containers in lightweight constructors.** Maps/hubs added to a struct are not initialized in every test or reduced-driver path; guard access with the container Initialized() check or initialize at construction, or a recovered panic turns into a hung test.
- **Stop long-running helpers by pid, never by pattern.** A sampler that writes a pid file and stops by pid is immune to the self-match trap where the stop pattern matches the shell running the stop command.

- **A stop signal must be one the peer implements.** Before resending a "please stop" message, confirm the peer has a handler for it: a generic kill command may only fire for sessions that registered a trigger and silently ignore every other session, while the stream-end frame is what actually tears the producer down. Re-sending the wrong signal looks healthy in the logs and changes nothing. For a shared or transport path, tabulate every consumer first — `sender MsgId/route | receiver Finder key` — and if any row is asymmetric the fix belongs in that consumer's layer, not in the shared path.
- **A resend/tombstone table needs its own lifecycle watch.** A best-effort table that only grows hits its cap and then silently drops new entries, so the resend capability disappears exactly when it is needed. Alert on the cap anchor, not on the table's existence.
