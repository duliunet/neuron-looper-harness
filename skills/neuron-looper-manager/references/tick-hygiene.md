# neuron-looper-manager — moved from SKILL.md (§4, §5)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 4. Tick hygiene (written into the tick prompt's expectations)

- Watermark = max `updated_at` seen; pull `updated_after=<watermark>` (encode `+` as `%2B`).
- Only other people's notes and new issues count; our own comments are logged, not pushed.
- Empty tick: no commit — fold into one row `HH:MM–HH:MM (N 次) 0 | 0`; commit when
  something real lands.
- Before claiming "nothing new", sanity-pull once with an earlier watermark to prove the
  pipe works (first empty tick of a session only).

### 4.1 Idle back-off (standing rule)

```
base N ──(3 empty ticks in a row)──→ 3N ──(new issue / others' note)──→ base N
```

- Count consecutive empty ticks in the inbox spec status head (`定时任务` row: `空轮 k/3`);
  any tick with real content resets it to 0.
- On the 3rd empty tick: delete the job, then create the same prompt at 3× the base
  interval (one level only, never 9×), off the :00 / :30 marks (e.g. 30m → `7,37 * * * *`).
  If the inbox job id is not in the client's session-job list, warn — it may be a leftover
  from the retired `looper-goal-cron` plugin (removing that directory and restarting OpenCode
  stops those timers).
- At the backed-off cadence, the first tick that finds real content re-arms at the base interval
  after recording it. A subagent delivery handed back on the main thread does not touch the
  cadence (it belongs to the work contract, not the tick).
- Every re-arm is written to the status head: `job <id> · <cadence> · base <N>m · backed-off
  since <time>` or `restored <time>`; the old job id is struck through, never left live
  (one job per loop).
- This is the only re-arm a tick may do on its own; it is part of the cadence the user armed,
  not a new loop.

## 5. When to stop and ask

- Interval / target milestone ambiguous
- A naming is ambiguous (which issue, how many at once) — ask once, never guess a code target
- A tick would need a decision listed in the milestone's own stop list
- The user's message during a loop conflicts with the armed prompt → delete the job, re-arm only
  after the user restates
