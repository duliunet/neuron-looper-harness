# <Project> genome — the project's entry seed (authoritative)

> Instance reference. **This is the entry seed.** At milestone, harness, brainstorm, engineering and pm entry it is the first project file read, before the working spec. Re-read it at every stage gate and again before any spec or code write. Keep it current by asking the user (at most 5 questions per entry); only a user answer adds or changes a row. Rules: `neuron-looper-core/references/term-pointers.md`.
> File name: `<prefix>.genome.md` (this skeleton is copied there). Fallback for instances not yet renamed: `terms.md`.
> Every spec's `Terms & Definitions` section copies rows from this table (the ID column is the index). Prose outside that table uses the plain name only, never a bare ID. The model never adds a term on its own. No independent review at term stage.

基因闸门: 宽限
根词上限: 12
名称上限: 8

## 词表

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | 类别 | 根/长 | 父词 | 旧称 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 (placeholder: replace) | <one plain name, ≤8 chars> | <one spoken sentence + one example> | <how to tell yes / no> | <values + units, or none> | <file:line or user-answer coordinate> | <spec sections · code symbols> | <test name, or n/a: no code use> | confirmed / 待复核 / retired | 需求·架构·算法·理论·逻辑·约束 (one) | 根 / 长 | <parent IDs, empty for a root> | <former names, 「；」 separated> |

Rules: IDs are never reused; retired rows stay as tombstones; a row exists only after a user answer, its `Source` names that answer; a root has no parent and a grown row names at least one live parent; after a row changes, its descendants are `待复核` until settled.

## 候选与不收

| 候选名 | 一句话来由 | 出处 | 状态 | 记录 |
|---|---|---|---|---|

## 已扫描的 spec

## 专有名词

| 名称 | 指什么 |
|---|---|
