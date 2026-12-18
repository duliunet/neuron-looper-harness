# opencode-context (canonical copy)

The optional OpenCode plugin that provides the per-turn context hook: entry pack, compaction
recovery reminder, `[checkpoint N]`, and advisory spec-lock renew / release. `index.js` imports
`entry-pack.js` and `checkpoint.js`; `entry-pack.js` imports `spec-lock.js`. OpenCode's built-in `/goal` and `/automation`
cover goals and scheduling; this bundle does not register those tools.

- **Version**: `2.3.0` (2.3.0: a missing or unknown `阶段` renders a restart line — set `brainstorm`, back to the discussion lane; the `ship` line names `gate3`. 2.2.1: the `testify` / `gates` next-artifact lines name the testify Skill-call coordinate, plan card, evidence tier and `receipt-check.py --strict`. 2.2.0 adds the per-request `Genome alignment:` line — `alignment.js` compares the
  spec's Terms table with `<inst>/references/<prefix>.genome.md` and renders `OK` / `DRIFT` / `N/A` /
  `MISSING-TERMS` / `UNPARSABLE`; the `testify` phase now maps to `neuron-looper-testify/SKILL.md`).
  2.1.0 renders the v79 phase line (`阶段: <phase> · 下一产物: <artifact> · 参考: <file>`) from the
  state head's `阶段` value, accepts the legacy `阶段规则` alias, and normalizes the pre-v79 values
  `entry` / `discussion` / `build`. 2.0.0 drops the former `goal_*` tools, the goal continuation loop, and the
  `Cron*` tools, and renames the bundle from `goal-cron`. Bump it when the bundle changes.
  Reinstalling under id `opencode-context` does not carry over 1.x `looper:active:` storage;
  checkpoint and compaction-recovery stay disarmed until the milestone (or recovery) skill is
  invoked again.
- **Canonical source**: this directory, shared through the same repository as the skill.
- **Install** (OpenCode only, by hand, no installer script): 1) `node --test` here must be green.
  2) No other plugin under `~/.config/opencode/plugins/` may provide a per-turn context hook (two
  hooks inject twice; delete a leftover `looper-goal-cron` copy first, or it will inject twice and still register the retired goal / cron tools). 3) Copy this directory to `~/.config/opencode/plugins/looper-context/`
  (Windows: `%USERPROFILE%\.config\opencode\plugins\looper-context\`). 4) Restart OpenCode. Verify = compare the
  installed files with this directory; roll back = delete the copy and restart. The copy under
  the client's global plugin directory is a deployment, not a second source — edit here,
  reinstall there. Without the plugin, the harness follows the same text rules.
- **One provider only**: this bundle ships its own hook, and is the only mode-A provider
  (the standalone anchor adapter was retired on 2026-10-31).
- **Install is gated (v61)**: probe the harness hook read-only first. Only a green OpenCode probe
  plus explicit consent may construct or install this bundle, and that round runs `node --test`
  here. Codex / Gemini / unknown install nothing and record `opencode-context=skipped` or
  `not applicable`; never install it there.
- **Spec lock (v61, optional)**: `spec-lock.js` reads the advisory per-spec session lock written by
  `neuron-looper-harness/scripts/spec-lock.py` (`<spec-dir>/.spec-locks/<spec-stem>.json`). A
  session's own live lock selects its spec before any pointer; another live session's claim
  yields `spec-locked` and injects nothing; an expired lock is ignored. The plugin renews on an
  owner hit and releases on the session-end hook; the CLI owns acquire / status / gc / release,
  so a harness without the hook gets the same discipline. The lock is advisory: it never blocks
  spec reads or writes. Without a lock file (a single-session workspace) selection runs as usual.
- **Entry pack**: status head + current slice card + pending decisions (6 KB ceiling, water-filling
  across blocks), plus the spec path, a phase line when the state head carries a unique `阶段` marker
  (`阶段规则` still accepted): phase · next artifact · reference, and one `Genome alignment:` line per
  request (`alignment.js`; the genome is resolved from the instance references). A missing, duplicate
  or unknown `阶段` renders the restart line instead (`阶段: 缺失或未知 → 设为 brainstorm，回讨论态重新开始`, 2.3.0); a missing genome renders `N/A`. An unchanged pack is
  suppressed after its first injection, but a compact `[entry-anchor]` line (spec · phase ·
  `Genome alignment`) is appended every turn, so the verdict is never stale in front of the model. A long status head or a short pending table no longer truncates the
  current slice card. **Domain selection (v60)**: env pin > this turn's
  `@<prefix>-looper-milestone` mention > the session's subdirectory > the workspace default
  pointer > a lone pointer; an injected entry-pack message never counts as a mention, and the
  mention is part of the cache key. Multiple pointers without a pinned prefix fail closed
  (`ambiguous-prefix`); a looper session (or any session with an ambiguous / broken pointer) gets
  one visible diagnostic per session, while a plain session in a directory without `.vscode/docs`
  stays silent.
- **Diagnostics**: `node assets/opencode-context/entry-pack.js <session-directory>` prints selection,
  prefix/spec path, status, stage, candidates, sections and truncation without emitting the spec
  body. It previews this bundle, not the running server or its deployed version.
- **Compaction recovery**: recognizes summary and native checkpoints and successful
  `session.compaction.ended` events, deduplicates the signals for the same compaction, and
  appends one one-shot reminder. Since 2.3.0 the reminder also says that the slice-exit checklist (including the
  screenshot line) and the evidence-tier requirement must survive compaction, and that
  `status-report.md` §3 is re-read before the next slice exit. It consumes the newest checkpoint, so a second compaction is not
  blocked by the first. State is in memory; restarts, missed/redelivered events, repeated
  compactions and real provider event shapes still need field verification.
- **Checkpoint scope (v53)**: `[checkpoint N]` fires only after the session explicitly invoked a
  `*-looper-milestone` skill; an armed checkpoint outside the loop is consumed.
  `NEURON_LOOPER_CHECKPOINT_SCOPE=always` restores the unconditional behaviour. A plugin reload
  restores that arming state from storage, but the tool counter itself restarts at 0.
- **Self-test**: `node --test` in this directory must stay green before an install. The repository
  root also carries `scripts/test-all.py` for the JS suites and the two Python script tests (it skips this suite when `node` is missing).
- **Injection size**: the pack is injected per request (up to ~6 KB). An unchanged pack is
  suppressed for the rest of the session (SHA-1 of the rendered text); a compaction resets
  that suppression so the next turn can re-inject.
- **Slice exit**: the slice-exit checklist (harness `references/status-report.md` §3) is the
  rule, filled by the model on every runtime.
