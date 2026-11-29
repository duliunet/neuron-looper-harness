# goal-cron bundle (canonical copy)

The workspace plugin that provides `goal_*` tools, `Cron*` tools, the goal continuation loop
**and** the per-turn context hook (entry pack + construction checkpoint + compaction recovery).
`index.js` imports its own `entry-pack.js` / `checkpoint.js`, so the hook and goal / cron cannot
be split without a refactor.

- **Version**: `1.6.0` (skeleton v61; 1.4.0 adds `i18n.js`; 1.5.0 adds `slice-check.js`; 1.5.1 rewords the slice-exit prompt line; 1.5.2 switches ⑤ to the done share, skeleton v70; 1.5.3 adds the user skills root to the gate lookup and lets the real-gate tests skip in an installed copy; 1.6.0 removes `slice-check.js`, whose gate script is not part of this repository). Bump it when the bundle changes.
- **Canonical source**: this directory, shared through the same repository as the skill.
- **Install** (OpenCode only, by hand, no installer script): 1) `node --test` here must be green.
  2) No other plugin under `~/.config/opencode/plugins/` may provide a per-turn context hook (two
  hooks inject twice). 3) Copy this directory to `~/.config/opencode/plugins/looper-goal-cron/`
  (Windows: `%USERPROFILE%\.config\opencode\plugins\looper-goal-cron\`). 4) Restart OpenCode. Verify = compare the
  installed files with this directory; roll back = delete the copy and restart. The copy under
  the client's global plugin directory is a deployment, not a second source — edit here,
  reinstall there.
- **One provider only**: this bundle ships its own hook, and is the only mode-A provider
  (the standalone anchor adapter was retired on 2026-10-31).
- **Install is gated (v61)**: probe the harness hook read-only first. Only a green OpenCode probe
  plus explicit consent may construct or install this bundle, and that round runs `node --test`
  here. Codex / Gemini / unknown install nothing and record `goal/cron=skipped` or
  `not applicable`; never install it there.
- **Spec lock (v61, optional)**: `spec-lock.js` reads the advisory per-spec session lock written by
  `neuron-looper-harness/scripts/spec-lock.py` (`<spec-dir>/.spec-locks/<spec-stem>.json`). A
  session's own live lock selects its spec before any pointer; another live session's claim
  yields `spec-locked` and injects nothing; an expired lock is ignored. The plugin renews on an
  owner hit and releases on the session-end hook; the CLI owns acquire / status / gc / release,
  so a harness without the hook gets the same discipline. The lock is advisory: it never blocks
  spec reads or writes. Without a lock file (a single-session workspace) selection runs as usual.
- **Entry pack**: status head + current slice card + pending decisions (6 KB ceiling, water-filling
  across blocks), plus the spec path and a stage-reference hint when the state head carries a
  unique `阶段规则` marker. A long status head or a short pending table no longer truncates the
  current slice card. **Domain selection (v60)**: env pin > this turn's
  `@<prefix>-looper-milestone` mention > the session's subdirectory > the workspace default
  pointer > a lone pointer; an injected entry-pack message never counts as a mention, and the
  mention is part of the cache key. Multiple pointers without a pinned prefix fail closed
  (`ambiguous-prefix`); a looper session (or any session with an ambiguous / broken pointer) gets
  one visible diagnostic per session, while a plain session in a directory without `.vscode/docs`
  stays silent.
- **Diagnostics**: `node assets/goal-cron/entry-pack.js <session-directory>` prints selection,
  prefix/spec path, status, stage, candidates, sections and truncation without emitting the spec
  body. It previews this bundle, not the running server or its deployed version.
- **Compaction recovery**: recognizes summary and native checkpoints and successful
  `session.compaction.ended` events, deduplicates the signals for the same compaction, and
  appends one one-shot reminder. It consumes the newest checkpoint, so a second compaction is not
  blocked by the first. State is in memory; restarts, missed/redelivered events, repeated
  compactions and real provider event shapes still need field verification.
- **Checkpoint scope (v53)**: `[checkpoint N]` fires only after the session explicitly invoked a
  `*-looper-milestone` skill; an armed checkpoint outside the loop is consumed.
  `NEURON_LOOPER_CHECKPOINT_SCOPE=always` restores the unconditional behaviour. A plugin reload
  restores that arming state from storage, but the tool counter itself restarts at 0.
- **Language (1.4.0)**: `i18n.js` holds the user-facing strings and date formats (weekday, today / tomorrow,
  date order) for `zh-CN` and `en`. The language comes from `user_language` in the milestone
  `references/project.md` looper-project block (the session's own milestone first; without a prefix,
  only when all milestones agree). The plugin cannot see the language of the latest user message when
  a command or timer fires, so missing / invalid → `zh-CN`, the pre-1.4 output; another valid tag → `en`.
  Never warns. Model-facing prompts (goal, checkpoint, entry pack) are not translated.
- **Self-test**: `node --test` in this directory must stay green before an install. The repository
  root also carries `scripts/test-all.py` for the JS suites and the two Python script tests (it skips this suite when `node` is missing).
- **Known limit**: the pack is injected per request (up to ~6 KB); there is no change-aware
  suppression yet.
- **Slice exit (1.6.0)**: the slice-exit checklist (harness `references/status-report.md` §3) is the
  rule, filled by the model on every runtime. The per-round prompt and reminder repeat it in one line:
  每片收尾：冒烟+部署绿后立即填切片出口清单（testify/smoke/deploy/review/plan/⑤ 已完成 x/y≈p%（剩 n 项）· 下一步）。
  `goal_complete` / `goal_pause` run no gate script.
