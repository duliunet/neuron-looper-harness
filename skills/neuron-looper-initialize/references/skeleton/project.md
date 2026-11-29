# looper-project config (per-person)

> Each person's own `<prefix>-looper-milestone` holds this block; harness and engineering
> read it and never hardcode a personal preference. Generated with the defaults below —
> the owner opts in by editing the value.

```json looper-project
{"auto_push": false, "agent_runtime": "generic", "progress_file": "<workspace-relative path>", "progress_checks": []}
```

| Field | Meaning |
|---|---|
| `code_repos` | Optional list of workspace-relative code repo paths (e.g. `["group/repo"]`) for the entry audit (which repos to grep the spec's symbols in). Precedence: `code_repos` > paths inferred from the spec. Omit it when the spec paths already name the repos. |
| `user_language` | Optional BCP 47 tag for every user-facing report and spec prose this milestone writes (e.g. `zh-CN`, `en`). Absent → the language of the user's most recent message. Read by the agent only; no script validates it, so a missing or unknown value never fails or warns. See `neuron-looper-harness/references/status-report.md` §2. |
| `framework_repo` | Optional workspace-relative path of the shared framework-substrate repo this project builds on (discipline 0). Absent → the project has none, or it is named in the instance's corpus. |
| `auto_push` | `true` = engineering SHIP commits **and pushes** without asking (the owner's standing authorization). `false` / absent = commit, then ask before pushing. |
| `agent_runtime` | `opencode` \| `generic`; missing = `generic`. Set by initialize from runtime detection. opencode 有插件兜底；generic 无插件，同一清单由模型执行；规则不变. |
| `progress_file` | Workspace-relative path of the one file holding this milestone's current progress (a state head, plus plan rows when the spec has them). Tier R reports read only this file; tier D slice exits rewrite its state head. Pick an existing spec file by evidence (the working spec when its state head is current); never create a parallel tracker. Absent → tier R reports "no progress file declared" and asks. |
| `progress_checks` | Optional list of at most 2 read-only commands that cross-check `progress_file` (e.g. the main repo's last commits). Tier R runs only these; no builds, tests or full-workspace sweeps. Machine-specific commands (absolute paths) go to a gitignored `*.local.md`. |
| `entry_keyword` | Optional phrase that, when the user mentions it, makes reading `pointer_table` the first step (skeleton `SKILL.md` § 0a). Absent → no entry keyword. |
| `pointer_table` | Workspace-relative path of the project's keyword pointer table (pointers only, no definitions). Required when `entry_keyword` is set. |
| `batch_regression` | Optional path of the project batch-regression ledger (default `docs/<prefix>/👀-batch-regression.md`). Human/device-only checks append here; unified pass after package delivery. See `neuron-looper-harness/references/batch-regression.md`. |
| `evidence_max_mb` | Optional per-file size cap (megabytes) for committing hard-to-regenerate evidence under `runs/` (default `5`). Files over the cap, and always-large types (dumps / cores / pcaps / archives / installers·binaries), stay local with a `MANIFEST.md` row instead of entering git. See `neuron-looper-harness/references/workspace-layout.md` § Evidence binning. |

Before pushing, check branch / upstream with `neuron-looper-harness/scripts/gitfacts.sh state <repo>`; no upstream or no remote → skip the push, not a failure.
