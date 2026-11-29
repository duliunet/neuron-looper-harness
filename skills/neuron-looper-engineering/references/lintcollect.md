> neuron-looper-engineering reference (formerly the standalone lintcollect skill). **Read when**: Stage 5 DISTILL consolidation, the same mistake is recorded twice, or the user asks to turn a rule into an automatic check.

# Lint collect — lessons to automatic checks

Purpose: turn lessons that a machine can check into real checks, so the same mistake fails a build instead of relying on an agent remembering a prose rule. Prose rules stay for everything a machine cannot judge.

**Boundary — this skill holds the method only.** Every check script, lint config, fixture and ledger lives in the project, never in a skill folder:
- repo-level checks (apply to anyone building the code) → the code repository, e.g. `<repo>/scripts/lint/` + the repo's lint config (`.golangci.yml`, `.eslintrc`, …);
- process / project-workflow checks (spec gates, evidence paths, data-window guards for agent runs) → `<prefix>-looper-milestone/references/lint/` (scripts) with its index `<prefix>-looper-milestone/references/lint-ledger.md`.
When unsure: does the check read source code / config that ships? → repo. Does it read specs, run logs or agent output? → milestone.

## When it runs

| Trigger | Do |
|---|---|
| engineering Stage 5 DISTILL consolidation (milestone close, 5 captured slices, or user asks) | screen every captured `📝 待整理` line + new case-law entries (§1) |
| same mistake recorded twice in case law / review findings | screen that mistake immediately |
| user asks to turn a rule into a lint / automatic check | §1–§4 for that rule |

Never runs on its own schedule; never edits code outside a check's own files.

## §1 Screen — is it machine-checkable?

For each lesson answer three questions; all yes → candidate, otherwise it stays prose.
1. **Observable**: the violation leaves a trace in a file the check can read (source text, config value, file hash, path, log line, JSON field).
2. **Decidable**: a pass/fail can be stated without judgement (a pattern, a value, a hash, a range, a presence/absence).
3. **Low false-positive**: legitimate code rarely matches, or the exceptions can be listed in an explicit allow-list.

Typical candidates: forbidden call or import; forbidden literal (e.g. a holdout start timestamp) outside one guard file; locked config value / table changed (hash check); secret printed or committed; required field missing in a config loader; wrong path for scratch / evidence. Typical non-candidates: "keep it elegant", "ask before deciding", design trade-offs.

## §2 Pick the cheapest mechanism

Prefer, in order:
1. a rule in an existing linter the repo already runs (enable a linter / add a pattern) — no new code;
2. a short shell / script check (grep, hash compare, JSON field check) — one file, one purpose, exit non-zero on violation with a one-line message naming the lesson;
3. a language-level test (e.g. a Go test that walks the AST) — only when 1–2 cannot express it.
No new framework, no daemon, no network. Respect the project's tool constraints (e.g. which search tools exist on the host).

## §3 Draft with proof

Each drafted check ships with:
- `bad` fixture: a minimal sample that must fail;
- `good` fixture: a minimal sample (or the current tree) that must pass;
- a run line showing both results, plus a run on the current tree. **If the current tree already fails, stop and report the existing violations — never "fix" code to make the new check pass without the user.**
- a ledger row (§5).
Drafts live in a `draft/` subfolder of the chosen location and are not wired into any build yet.

## §4 Approval and wiring

- Present all drafts of one round on one decision card: per rule — the lesson, what it blocks, where the script lives, false-positive risk, current-tree result. Options per rule: approve / keep as prose / revise.
- Only the user approves; an agent's relayed approval is not approval.
- Approved: move out of `draft/`, wire into the existing entry point (lint config, build script head, test suite, or the milestone gate script), and add `（已有自动检查：<check id>）` to the matching prose rule so the two do not drift.
- Wiring a check into a release build script, CI, or anything that can block a production deploy is a config change: it needs its own explicit yes even when the rule itself was approved.
- Never commit or push unless the project's own SHIP rules allow it.

## §5 Ledger

One row per check in the ledger file (repo checks: a `LINT_LEDGER.md` beside the scripts; process checks: the milestone `lint-ledger.md`):

`| id | lesson (one line) | source (case-law entry / slice) | mechanism | location | status draft/active/retired | approved (date, by user) |`

Retired checks keep their row with the reason; the ledger is append-only like case law.

## Fatal rules

① Scripts and configs never live in a skill folder. ② No check goes active without the user's own approval. ③ A new check that fails on the current tree reports, never auto-fixes. ④ Every check has a bad and a good fixture. ⑤ Keep this method generic: no project, host, version or date names — those belong in the ledger or case law.
