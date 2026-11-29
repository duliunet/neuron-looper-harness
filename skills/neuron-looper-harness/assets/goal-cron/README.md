# goal-cron bundle (canonical copy)

The workspace plugin that provides `goal_*` tools, `Cron*` tools, the goal continuation loop
**and** the per-turn context hook (entry pack + construction checkpoint + compaction recovery).
`index.js` imports its own `entry-pack.js` / `checkpoint.js`, so the hook and goal / cron cannot
be split without a refactor.

- **Version**: `1.5.3` (skeleton v61; 1.4.0 adds `i18n.js`; 1.5.0 adds `slice-check.js`; 1.5.1 rewords the slice-exit prompt line; 1.5.2 switches ⑤ to the done share, skeleton v70; 1.5.3 adds the user skills root to the gate lookup and lets the real-gate tests skip in an installed copy). Bump it when the bundle changes; the installer's
  `--verify-only` compares the installed files against this canonical copy and fails on drift.
- **Canonical source**: this directory, shared through the same repository as the skill.
- **Install**: `neuron-looper-initialize/scripts/install-goal-cron.sh` (OpenCode only, plan by
  default, `--yes` to apply, `--force` to replace, `--verify-only` never writes). The copy under
  the client's global plugin directory is a deployment, not a second source — edit here,
  reinstall there.
- **One provider only**: this bundle ships its own hook, and is the only mode-A provider
  (the standalone anchor adapter was retired on 2026-10-31).
- **Install is gated (v61)**: probe the harness hook read-only first. Only a green OpenCode probe
  plus explicit consent may construct or install this bundle, and that round runs `node --test`
  here. Codex / Gemini / unknown install nothing and record `goal/cron=skipped` or
  `not applicable`; never run the installer there.
- **Spec lock (v61)**: `spec-lock.js` reads the advisory per-spec session lock written by
  `neuron-looper-harness/scripts/spec-lock.sh` (`<spec-dir>/.spec-locks/<spec-stem>.json`). A
  session's own live lock selects its spec before any pointer; another live session's claim
  yields `spec-locked` and injects nothing; an expired lock is ignored. The plugin renews on an
  owner hit and releases on the session-end hook; the CLI owns acquire / status / gc / release,
  so a harness without the hook gets the same discipline. The lock is advisory: it never blocks
  spec reads or writes.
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
  root also carries `scripts/test-all.sh` for both JS suites and shell syntax.
- **Known limit**: the pack is injected per request (up to ~6 KB); there is no change-aware
  suppression yet.
- **Slice exit gate (1.5.0)** — *no-.sh trial: `gate.py` is removed, so this check finds no gate script and skips silently; the checklist in the skills is the rule*: `slice-check.js` runs `gate.sh slice <spec>` (harness `scripts/gate.py`,
  found by walking up from the spec to `skills/neuron-looper-harness/`, or `$NEURON_LOOPER_GATE`) before
  `goal_complete` and `goal_pause`. A found slice record missing `testify✓`, review evidence or
  `已完成 x/y≈p%` (legacy `剩余` accepted; p must match x/y) refuses the call and tells the model what to fill in. `goal_pause` takes
  `slice_unfinished: true` to pause mid-slice without the check. No spec, no gate script, no python or
  no slice record = skip silently. The per-round prompt and reminder carry one line:
  每片收尾：冒烟+部署绿后立即填切片出口清单（testify/smoke/deploy/review/plan/⑤ 已完成 x/y≈p%（剩 n 项）· 下一步）；gate.sh slice 可选 (1.5.2).
- **The rule lives in the skills, not here (1.5.1)**: the slice-exit checklist (harness `references/status-report.md` §3) is
  filled by the model on every runtime. The `goal_complete` / `goal_pause` refusal is an **OpenCode-only bonus**; a machine
  without this plugin (`agent_runtime: generic`) follows the same checklist with no plugin backstop.
