# Brainstorm — veto, case table, cost model, output contract, anti-patterns

## §3 Veto format and case status

```
动的风险 X (本轮现场证据: 文件+符号 或 本轮实测数字) > 不动的代价 Y (💸 台账第 N 行)
```

- A vote citing only §4 history, without this-round live evidence, is invalid → "needs-premise", to the harness Design court.
- A §4 row's status is set after milestone Gate -1 checks its coordinates: mechanism symbol alive and unrewritten, metric unchanged → **binding** (may veto); rewritten / dead / metric changed → **clue** (remind only; re-measure to veto). No coordinates = clue.

## §4 Idea → veto table (rows live in the instance lens)

Row rules: ① record who proposed it — a user idea that dies keeps a revival clause; an AI-inferred clue does not by default. ② Coordinates are mandatory. ③ Date the row.

```
日期 | 谁提的 (用户/AI反推) | 测的机制 (文件+符号) | 测法坐标 (commit · 数据 · 口径) | 结论 | 复活条款
```

## §5 Cost model (three accounts)

| Account | Question |
|---|---|
| Benefit | steady-state and extreme-case improvement, in native units (③) |
| One-time cost | how many sites, shared interfaces touched, rebuilds required |
| Ongoing cost | new config / magic constants, drift to monitor, version thresholds |

The instance lens adds its domain line (e.g. mixed-version cost).

## §6 Output contract (discussion deliverables = these working-spec sections)

```
术语与口径 (Terms & Definitions)  rows copied by ID from <prefix>-looper-milestone/references/<prefix>.genome.md (fallback terms.md) (a new or changed term is written there first, and only after the user answered the model's question: name · one-line definition · parent · category);
              other sections cite terms by name or ID and carry a `依据：` line (neuron-looper-core/references/term-pointers.md §1–§3, §6)
▶ 目标与进度  三层目标 + 进度 + 未勾项 (头部文件, §2b)
决策路径      六问逐条一句话结论 (表)
外部可行性    §2a 可行性卡 + 现有能力对比 + 用户确认 (仅当方向依赖外部事实)
外部资料      问题 / 来源 / 版本 / 日期 / 结论 / 状态 (仅当本轮用了外部资料)
方案对比      2-3 个方案 | 取舍 | 推荐 (推荐第一)
假设 / 证伪判据 / 显式反例
【当前可开工项】 含 档位: 微调 / 纯重构 / 范式重写 —— 仅当 §2b 开工门槛满足才写, 否则写「无 (短期 x%)」
💸 不动的代价台账  新增或更新的行
否决留档      按 §4 字段, 带坐标
```

**Discussion briefing.** Before each question and whenever you summarize the spec, open the message with this brief in the user's preferred language or, if unset, the language of the current discussion. Keep the status flow, option cards and alignment-report page. The brief precedes the question panel.

1. State the conclusion or deliverable and its path in one sentence.
2. Draw a compact plain-text tree (`├─`, `└─`) of modules, slices or steps, followed by exactly one flow line using `->`.
3. Number the open items or decisions, one short line each with a recommended default. If none remain, say so.

```
The draft at <spec path> adds a preview before import.
Import
├─ Preview
└─ Confirm
Select -> Preview -> Confirm
1. Invalid rows — recommend skipping them and listing the errors.
```

Before any panel run the term-pointer gate items that `neuron-looper-core/references/term-pointers.md` §7 assigns to `brainstorm panel`; before offering 开干 run the items it assigns to `brainstorm 开干`. FAIL → ask the user (never add a term yourself), never offer 开干; in the grace period the §7 grace-period items are warnings the panel must say aloud.

Close with the question panel: gate met and ▶ 开发计划 delivered → 开干 / 继续讨论 / 搁置; else 继续讨论 (下一问: 第 N 项) / 搁置. Every answer card / question widget (答题卡) is preceded by an option card that lists the recommended option first, tagged `（推荐）`, and states the reason in one plain-language sentence (in the card or immediately before the panel); if none is recommendable, write `本次不做推荐，因为 <一句话>` and do not invent a tag. 开干 hands to the milestone (spec → 施工中); this skill stops there.

Gate 0 record carries the brainstorm-loaded receipt (the `<prefix>-brainstorm` instance invoked via the Skill tool, which Reads this method itself; one coordinate); a hand-written Gate 0 without it is `brainstorm✗`.

Diagnosis cap: seven rounds without a result or the 3rd root-cause pivot → blocker card into ⏳, then ask; an unreproduced cause or the 2nd pivot → discriminating experiment. Full text: `neuron-looper-core/references/disciplines.md` § Diagnosis cap.

Exit git sweep (开干 or 搁置; not 继续讨论): run the 3-level scan per `neuron-looper-harness/references/git-report.md`; report root / depth / per-repo branch + HEAD + uncommitted + unpushed, even when clean.

### Required alignment-report page when a question batch can close (hard rule)

A brainstorm discussion usually has several questions in one batch. When that batch has been asked and the model judges the batch can be closed, deliver one alignment-report page right away. Do not wait for the user to say the discussion is finished, to start building, or to shelve it. The page is an openable Page, kept short. Write it in the user's preferred language; if none is set, use the language of the current discussion. Do not hardcode one language. A chat summary, or leaving the discussion draft only in the spec, does not replace it.

Form only: an openable page, concise, with figures, and one table of settled definitions. Do not copy any project's model definitions into this generic rule.

- Open with one sentence that states the aligned conclusion.
- Prefer figures.
- One table of settled definitions, with columns: number, definition, conclusion, status and decision time.
- Do not list the model's own extra reading as still to be aligned. List only definitions the user has settled, and items the user named as still open.

Project `<prefix>-brainstorm` instances do not restate this rule. Delivery stays in this section.

## §7 Anti-patterns

| Anti-pattern | Why fatal |
|---|---|
| "Let me write a probe first" mid-discussion | no baseline, no ledger; later poses as a measurement; probes belong to construction Stage 2 |
| "It works after restart" as proof | restart wipes process state; says nothing about the code |
| Old veto suppresses a new idea | an old veto binds only the same method and combination |
| Stopping at question ⑤ | skipping ⑥ books the cost of not changing as 0 |
| Three questions at once | reader load; one question, with options |
| Asking to start with no goals or short < 90 % | forces a decision on an incomplete design |
| Questions not tied to a goal item | the user cannot see how far from start they are |
| Options only inside the picker | blind choice; option cards first |
| An option card / 答题卡 with no `（推荐）` and no `本次不做推荐，因为 …` | the user cannot see what to pick or why; mark a recommendation (first) or say none is recommendable and why |
| A concept restated in its own words in a later section, or a new synonym | two definitions drift; the reader picks one silently — cite the ID |
