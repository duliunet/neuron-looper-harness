# Language and aliases

> **Read when**: writing a question, an option list, a new spec or doc, or a reply; matching a user pick; naming a genome or spec heading. Loaded from `neuron-looper-core`; other skills point here rather than restating the table.

## Current language

Questions, option labels, new specs, new docs, and replies use the **user's current language** (this turn, or the language already in use in the session), except the templates in § Machine keys. Do not rewrite a file that already exists: **existing project docs keep the language they were written in**. New rows or sections in that file follow its established language.

Skill bodies and trigger words in this repository stay English. When writing a **new** fixed heading, use the canonical English name below; when reading or matching, the Chinese alias is the same heading. Exception: the machine-key templates in § Machine keys stay verbatim.

## Keywords the user may type or pick

Either form is the same answer. When asking, label options in the current language; when matching, accept both (and the extra spellings in the notes column).

| Canonical (English) | Chinese alias | Notes |
|---|---|---|
| `accept` | `收` | Term admission: take the recommended name, definition, parent, and category |
| `edit` | `改` | Term admission: edit one or more of those fields. `change` is also accepted |
| `reject` | `不收` | Term admission: record the rejection; do not ask again unless the user raises it |
| `later` | `以后再问` | Term admission: leave it as a candidate |
| `accept-chain` | `整条按建议` | Term admission: accept the whole parent chain as recommended |
| `[auto]` | `【自动档】` | Gear mode. Also: `自动档`, `auto`, `auto gear`, `auto-mode`, `gear=auto` |
| `[manual]` | `【手动档】` | Gear mode (default if unset). Also: `手动档`, `manual`, `manual gear`, `manual-mode`, `gear=manual` |

## Canonical headings (English) and Chinese aliases

`term-gate.py` accepts both. A genome or spec may use either form; do not translate a heading already in a file just to match the canonical name.

| Canonical English | Chinese alias | Where |
|---|---|---|
| Terms & definitions | 术语与口径 | Spec section |
| Term table | 词表 | Genome section |
| Candidates & rejected | 候选与不收 | Genome section |
| Scanned specs | 已扫描的 spec | Genome section |
| Proper nouns | 专有名词 | Genome section (also: Proper names) |
| Genome gate | 基因闸门 | Genome config. Values: `grace` / `宽限`, `hard` / `硬` |
| Root cap | 根词上限 | Genome config |
| Name cap | 名称上限 | Genome config |
| Basis: | 依据： | Spec section line |
| Basis terms | 依据术语 | Plan-table column |
| Feature module | 功能模块 | Plan-table column |

Status words in the genome or the candidate table are likewise aliases: `pending` / `待问`, `accepted` / `已收`, `rejected` / `不收`, `reconfirm` / `待复核` (also `needs-review`), `retired` / `作废`, `confirmed`.

Category aliases: `need` / `需求`, `architecture` / `架构`, `algorithm` / `算法`, `theory` / `理论`, `logic` / `逻辑`, `constraint` / `约束`. Kind aliases: `root` / `根`, `grown` / `长`.

## Multi-round campaign aliases

The multi-round rules and templates (`neuron-looper-harness/references/round-convergence.md`) are written English-first. Write these headings, labels, markers and template phrases in the user's language; when reading or matching, every form in a row is the same token. `term-gate.py` exempts both ledger headings (`## ▶ Round ledger` and `## ▶ 轮次台账`).

| Canonical (English) | Chinese alias | Where |
|---|---|---|
| Multi-round campaign | 多轮专项 | State-head marker: `Multi-round campaign: on` / `off` · `多轮专项: on` / `off` |
| Campaign summary | 专项摘要 | Optional state-head row (Tier R readable) |
| Round ledger | 轮次台账 | Optional section `## ▶ Round ledger` / `## ▶ 轮次台账` after the state head |
| Track | 专项 | Ledger column (track ID) |
| Round | 轮次 | Ledger column |
| Row kind | 行类型 | Ledger column |
| discussion | 讨论 | Ledger row kind (`R0`) |
| round-end | 轮末 | Ledger row kind (`R1`, `R2`, …; the only kind that counts as a round) |
| replan | 重规划 | Ledger event row kind (`R<n>·replan` / `R<n>·重规划`; does not count as a round) |
| Open item IDs | 未结项编号 | Ledger column |
| Campaign completion | 专项完成度 | Round-end closing block and [remaining estimate] block |
| Round-end convergence | 轮末收束 | Title of the round-end closing block |
| Recommended next-round message | 推荐下一轮这样发 | Label of the recommended continuation prompt |
| continue | 继续 | Bare reply that may adopt the last recommended continuation prompt |
| Spec exhausted | 本 spec 已耗尽 | Derived state after formal `close` succeeds |
| Do not start now | 暂不启动 | Option on the next-goal brainstorm invitation |
| Brainstorm start prompt | Brainstorm 启动 Prompt | Label of the next-goal brainstorm start prompt |
| Development plan | 开发计划 | Plan section `## ▶ Development plan` / `## ▶ 开发计划` |

## Machine keys (verbatim, no English form)

Some templates are emitted and read back literally by the verification tools, so their Chinese headings and tokens stay verbatim in every language: the spec state head and slice card (`## ▶ 状态头`, `## ▶ 当前切片卡`, `## ⏳ 待你决定`; `neuron-looper-harness/references/work-kinds.md`), the PM card (`neuron-looper-pm/references/phases.md`), the gitlab issue skeleton (`neuron-looper-gitlab/references/issues-write.md` §3.8), the note / recall templates (`neuron-looper-bg-memory/references/note-template.md`, `recall.md`) and the batch-regression file (`neuron-looper-harness/references/batch-regression.md`). Cell values inside them follow the current language.
