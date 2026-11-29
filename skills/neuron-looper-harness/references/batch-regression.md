# Batch regression ledger (真机 / 人工统一回归)

> **Read when**: writing a `👀 人工复看` line · closing a slice that only a human / real device can verify · delivering a package / build / release (doc-cadence §2c) · the user says「统一回归」/「真机回归」/「batch regression」.

## Why

Per-spec `👀 人工复看` lines stay required (archive + close-on-automated-smoke). With many agents and many slices that cannot true-device smoke, those lines scatter. One project ledger collects them so a full package can be regression-tested once.

## Path

Default (create on first append if missing):

```
docs/<prefix>/👀-batch-regression.md
```

Relative to the vscode-config / docs root that already holds `docs/<prefix>/spec-*.md` (e.g. `.vscode/docs/<prefix>/👀-batch-regression.md`). **Not** under `skills/<prefix>-looper-milestone/`.

Optional override in `<inst>/references/project.md` `json looper-project`:

```json
"batch_regression": "docs/<prefix>/👀-batch-regression.md"
```

Absent → use the default above for this prefix.

## Ledger format

First create writes the heading + table. Later writes **append one row** (never rewrite history rows; mark `作废` instead).

```markdown
# 👀 Batch regression · <prefix>

> Append-only. Agents: who registers commits+pushes this file before reporting.
> Unified pass: after a full package / release (doc-cadence §2c), or on「统一回归」.

| id | spec / slice | 看什么 | 在哪 | commit / 版本 | agent | 状态 | 回归记录 |
|---|---|---|---|---|---|---|---|
| BR-001 | spec-… · S3 | … | 真机 / 生产面板 / … | abc1234 · v… | ses_… / agent | 待回归 | |
```

- **id**: `BR-<n>` monotonic in this file.
- **状态**: `待回归` · `通过` · `失败` · `作废` (duplicate / superseded — say why in 回归记录).
- **回归记录**: empty until a unified pass; then date · artifact version · pass/fail evidence (one line).

## Dual-write (every human-only check)

When a check is human / real-device only:

1. Keep one `👀 人工复看: 看什么 · 在哪 · commit/版本` line in the **working spec** (iron rule unchanged; never park `下一步: 等真机`).
2. **Append** a `待回归` row to this ledger with the same facts + agent id.
3. **Commit and push** the ledger (and the spec line) before the agent reports — same “whoever produces the evidence commits” discipline. Evidence dirs follow the size-split rule (`evidence_max_mb`, default 5; `MANIFEST.md` for oversize / always-large).
4. Slice / milestone may still close as `已收口` once agent-runnable checks are green.

Do not open a chat panel for each row under 【自动档】; the closing / package report lists open `待回归` rows.

## Unified regression (when)

Trigger any of:

- a package / build / release was delivered (mandatory step under doc-cadence §2c);
- the user says「统一回归」/「真机回归」/「batch regression」;
- 【自动档】closing report when the plan is done and the ledger has `待回归` rows (surface the list; do not invent device results).

### Procedure

1. Resolve the artifact under test (version · commit set · package id) — same Timeline facts as §2c.
2. Read the ledger; take every `待回归` row (skip `作废`).
3. For each row: run or guide the human/device check against **this** artifact; write `通过` / `失败` + one-line evidence into 回归记录; commit.
4. `失败` → open a fix slice pointing at `BR-<n>` (do not leave as silent chat).
5. Status-flow ⑤ / closing report: `batch-regression 待回归 x · 本轮通过 y · 失败 z`.

## Multi-agent

- Append-only; no force-push rewrite of others' rows.
- Row ownership = the registering agent until status leaves `待回归`; any agent may mark `通过`/`失败` during a unified pass if they hold the evidence.
- If two agents would register the same check, second row is `作废` with「dup of BR-<n>」.

## Must not

- Hold a spec open waiting for device results.
- Treat ledger rows as gates for SHIP / Gate 2 (automated smoke remains the gate).
- Drop the per-spec `👀` line (ledger alone is not enough for archive / next-session recovery of that spec).
