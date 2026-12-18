# Management lane (a milestone tick from neuron-looper-manager)

> Read when: the invocation's first line carries `[manager-tick]`.
> This lane is the control plane of the looper family. It is one of exactly three lanes: management / construction / discussion. There is no fourth lane and no mode question panel.

## 1. Entry and non-entry

- `neuron-looper-manager` prepends `[manager-tick]` to every scheduled tick: the cron prompt and the systemd `ExecStart` both carry it.
- A subagent work order (`【开工 …】`, manager skill §3) is **not** a management tick. That subagent runs the normal construction / discussion resolution, with code access.
- No marker → never this lane, even when the task looks like triage.

## 2. Allowed work

- Read the working spec's state head, `⏳` queue, inbox spec and open issue list.
- Triage GitLab issues through ★EXPLICIT INVOKE★ `neuron-looper-gitlab`; never hand-roll the API.
- Classify each new issue (engineering / app-data parsing needing a real machine / design-level / out-of-domain) and write the row plus the 「待你点名」 list the report carries.
- Write inbox rows, classification and status lines; append a `⏳` row when the user must decide.
- Report: status flow (state line · safety table · progress / tick list · Git sweep), triage table, 「待你点名」 list, unchanged items, next tick.

## 3. Forbidden work

- **Do the work inline.** Dispatch a subagent or write the item down; the tick itself never edits product code.
- **Run harness / engineering / testify in the tick.** Dispatch a subagent for them instead.
- Send anything to another session (there is no peer-messaging step in this lane; work reaches a subagent only through §3 of the manager skill).
- Edit or write product code, specs' design sections, or any repository file that is not an inbox / status record.
- Make a design decision, pick a plan, or flip a spec to `施工中`.
- Run a destructive command, deploy, or change a live service.

**Why**: a scheduled tick has no human watching the transcript. Dispatch keeps the heavy work in a subagent whose report the main thread can audit, and keeps the tick itself a cheap, repeatable control-plane pass. The tick's job is to *show and route* the work, not to become the worker or silently flip a decision.

## 4. A tick whose task is design or construction

The tick does not do that work inline. It may dispatch a subagent, and it also writes:

1. the requirement (or the design question) into the inbox spec,
2. the classification row, and
3. a dispatch line carrying what a subagent needs: the issue id, the kind of work, the
   machine state required, and what must be decided first.

Never silently downgrade a build task into "nothing to do".

## 4b. What happens after dispatch (outside this lane)

An issue is selected → the main thread leaves the management lane and follows the manager
skill's §3: one subagent per issue, explicit `/<prefix>-looper-milestone` first line, claim
recorded, delivery reviewed on the main thread. That flow is work, not a tick — it may edit
code and it may take hours.

## 5. Loop cap

The 7-round diagnosis cap applies here too: if the same blocker survives seven triage / diagnosis rounds without a decisive result, stop, report the evidence and the options, and do not start round eight. In a headless tick, write the `⏳` row and surface it in the report; do not spin.

## 6. Stage 0c in a headless tick

Management ticks still run Stage 0 / 0b / Gate -1 read-only (load the spec, calibrate, audit live / tombstone / dead symbols). Stage 0c's user-facing "next-step confirmation" becomes the tick report instead of a blocking question panel: there may be no human at the keyboard. Put any real decision into the inbox spec's `⏳` row and surface it in the report; do not wait for an answer inside the tick. Ticks use the current genome seed (`<prefix>.genome.md`, fallback `terms.md`) for the report line and never ask. Read the genome once at session entry, before the working spec. Refresh per `neuron-looper-harness/references/read-budget.md` §3. Stage 0d (gene scan, `neuron-looper-core/references/spec-control-detail.md`) does not run in a tick: open `待问` candidates are only counted in the report.
