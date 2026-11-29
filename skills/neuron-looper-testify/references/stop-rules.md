# Red cells, harness defects, running tasks, arm validity

> neuron-looper-testify reference. **Read when**: a red cell after a design change · an invalid run · a task-shaped run starts · before reading any A/B number

## One-line form (moved verbatim from SKILL.md)

- **§5b Arm validity** before any A/B number: arms are different binaries · control reproduces the field symptom · preconditions probed, empty aborts · arms start clean.
- **§5c Running tasks**: watch every 5 minutes from outside, one user-visible line each (`moving` / `stalled` / `over budget`); stop at 100% of budget unless the user extends it.
- **§4b Baseline mismatch → self-check first** (flags, environment, cached state, upstream merge, the case's selector / timeout); only a reproducing control run makes it a real change.

## 4. Classifying red cells after a design change

When an older suite is re-run after the design moved, a red cell is ambiguous: regression, or an
outdated expectation. Do not decide by reading code.

1. Re-run the red cell on the **previous verified commit** (control run).
2. Red there too → **expectation drift**: update the suite's verdict for the new design, keep both
   verdict variants so historical archives can still be recomputed.
3. Green there, red now → **regression**: it goes to the findings table as a product defect.
4. Flaky on both → **noise**: record the rerun count and the classification; never silently drop it.

## 5. Harness-defect stop rule

The test harness (probes, fake upstreams, judge scripts) is code too, and it fails.

- **Two invalid runs in one round → stop.** Report a `harness defect` finding with the cause,
  fix it, then resume once. Do not loop on a broken probe.
- Every invalid run is renamed (e.g. `_INVALID_<reason>`) and counted in the report, never deleted
  and never counted as evidence.
- A probe that has passed is not proof the product is right: every judge needs at least one cell
  that can go red (a control binary, a counter-example, a mutation).

### 5b. Arm validity — check before any A/B number is read

An A/B comparison is only as good as its arms. Each check below is cheap and each one, skipped,
produced a run that looked like evidence and was not:

| Check | How | What it catches |
|---|---|---|
| **The arms are different binaries** | Hash both; search each for a symbol only the change adds (present in new, absent in control) | A build script that hardcodes a sibling path builds the main tree even when run from a worktree of the old commit — both arms are the new code |
| **The control reproduces the field symptom** | Before comparing, confirm the control arm shows what the reporter saw (stuck, slow, wrong output); if it does not, the run is invalid, not green | The test environment lacks something the shipped package carries (a bundled helper tool, a config, a data volume), so both arms take a fallback path the field never takes — identical numbers that prove nothing |
| **Preconditions are probed, empty aborts** | Probe the state the scenario depends on (an index, a cache, a login) and abort with `INVALID` when it is empty | A build variant skips a startup step; the task "succeeds" in seconds over nothing |
| **Arms start from the same clean state** | Kill leftover child processes of the previous arm; remove output it produced that the next arm could pick up as input | A still-running child of the control arm competes for the disk; the previous arm's output becomes the next arm's input and inflates its counts |

In a **fix A/B**, the control (old build) must reproduce the field symptom; in a **discriminating experiment** (`discriminating-experiment.md`), the control is the known-good arm and a separate arm must reproduce it.

When two arms return the same number for a change that should move it, suspect the environment
before the code: list what the field has that the test bench does not.

### 5c. Watch a running task test every 5 minutes

A task-shaped run (an asynchronous job, a behavior-tree task, a background smoke or soak) can sit
idle for its whole budget while every process looks alive. Waiting for the completion notice turns
a stalled prerequisite into a doubled wall time. So, from the moment such a run starts:

- **The coordinator observes it every 5 minutes**, from the outside — evidence-file timestamps,
  the task hub's status / progress fields, the process list, the tail of the run's own log. Never by
  reading the tester's transcript. With no crew, the main thread watches its own run the same way.
- **Each observation is one user-visible line**: elapsed / budget · last progress signal and when it
  last moved · verdict `moving` / `stalled` / `over budget`.
- **No new output for 35 seconds → check once, immediately.** Before the next 5-minute observation,
  a silent run gets one proactive outside check: is the process alive, is the log/evidence file
  still growing, does the port or health probe answer? Silence past 35 s is a defect signal, not
  focus — record the check as one line, then either continue waiting or diagnose as *stalled*.
- **Stalled** = the progress signal did not move across two consecutive observations, or the task
  under test never started. Diagnose from the outside first (is it queued behind a prerequisite job —
  an index build, a warm-up, a lock?), then message the tester to stop and report.
- **At 100% of the brief's single-run budget**, tell the tester to stop after the current step;
  going further needs the user's go-ahead. A run never exceeds its budget silently.
- The tester brief says the run will be watched every 5 minutes, so the tester writes evidence
  incrementally (timestamped files, an append-only log) and keeps expensive prerequisites (indexes,
  caches, warmed instances) across rounds instead of rebuilding them each round.

## §4b Baseline mismatch → self-check first (moved from the entry, v71)

**§4b Baseline mismatch → self-check first**: when a measurement differs from the baseline or the expectation, **ask yourself first whether some precondition was missed** — startup flags, environment differences, cached state left by an earlier run, an upstream change merged in between, or the case's own selector/timeout — before calling it a product defect or a regression. Evidence: a hand-started backend launched without one of its required flags made the case API time out, and that was briefly read as "the new build regressed"; a click that never waited for the new window was read as "the UI does nothing". Test: only when one control run (same flags / previous build / warm cache) reproduces the difference is the baseline genuinely different.
