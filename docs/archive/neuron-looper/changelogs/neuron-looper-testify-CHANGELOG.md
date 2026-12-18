# neuron-looper-testify 变更史

> 运行时不读。判据变更加一行在最上面 (日期 · 改了哪条 · 为什么)。

- 2026-12-18 Batch independent reads in the test router and testcase reference without changing test order or receipt requirements.
- 2026-12-08 v82 · the cross-machine row: a `gate2` `smoke_recipe` naming a remote node makes `neuron-looper-debug` mandatory (`debug✓@…`).
- 2026-12-08 v81 · SKILL writes `阶段: testify` on entry, `gates` on a green receipt, back to `engineering` on red.
- 2026-12-08 v80b · receipt coordinate may be a commit hash; backend-only / library / framework slices close on `diagram` + test results, screenshots only for integrated UI.
- 2026-12-08 v80 · SKILL fatal ⑤⑥ + `screenshots.md` §1f + plan-card `Evidence tier` line: the receipt carries the call coordinate, plan card path and evidence tier; real-device screenshots only for an exercisable front-end/back-end integrated surface, otherwise a diagram + test results with the reason; `screenshot_gap {item, reason, fallback}` for what cannot be captured; body-bearing transcripts; a generic real-device checklist. Why: the testify leg was never invoked and screenshot ownership was unclear.
- 2026-11-27 v75 · `developer-side.md` · 核对测试在报告里用术语的大白话名称作单元格标签, 不用编号. (t655u)。
- 2026-11-27 v73 · §8 / `developer-side.md` · check-test cells are reported as a term × test matrix and 算法 / 理论 rows need a known-answer sample · 术语表升级为项目基因表 (term-pointers §6)。
- 2026-11-26 v72 #32 §8 developer-side (ported from instance copy): every new guard/branch needs a mutation proof (revert it alone, a named test must turn red; at least one test drives the real loop/callback); a user-added acceptance scenario is run as a test before anything ships, split by lifecycle phase — a false verdict stops the build. Why: a suite that stays green with the guard deleted proved nothing; a late false verdict on a user scenario shipped first.
- 2026-11-26 v72 #31 §8 term check tests: each in-scope term row's check test is its own T0 cell; a missing one is `FAIL`, never `NOT RUN`. Why: term-pointer gate item 7 needs a determinate verdict.
- 2026-10-31 v71 #22 test-plan-card: validate with `gate.sh record` (all four cards) instead of `--require gate2-record`; a `smoke_recipe` script must exist when the card is written. Why: lone-record specs passed; a card named a missing script.
- 2026-10-31 audit fixes: §1b.2 accepts a `change_tier=tweak` hand-back with `smoke_skipped` + reason (gate2-handoff); gate-lint step optional with a by-hand field check (`未运行` is not a gap); tool ladder drops a project-specific node-targeting note.
- 2026-10-31 §5d discriminating control-group experiment (new `references/discriminating-experiment.md`); §5b: fix-A/B control reproduces the symptom, discriminating control is the known-good arm. Why: a contested root cause was settled by a four-arm control run whose plan lacked the "both" outcome.
- 2026-10-30 Gate 2 second leg seeds the Test plan card from `engineering-testify-handoff` (harness gate2-handoff); no re-infer from diff alone.
- 2026-10-29 Gate 2 记录按 `gate2-record` 块校验: 报告前跑 `gate-lint --require gate2-record`; 裸 `✓` / 缺坐标按 `✗`; T1–T3 绿必须有独立 `smoke ✓` 坐标, T0 才可用 `n/a` + 原因。理由: 回执散在散文里时, 无法在判绿前区分「真的独立跑过」与「写了两个勾」。

- 2026-10-27 §1e 新增「联调验收 = 截图绿」: 前端页面 + 后端接口/RPC 的切片必须附一张能看出后端数据的截图 + 复现步骤, 并标注来源 (真实进程 / 本地单二进制 / mock); 无图 → 该单元 `NOT RUN`, 切片不得 PASS。mock 截图只能关版式格, 空态/错误态/加载态不能单独作绿; 无界面或无环境时须显式写缺口 (一行说明 / `👀 manual review`), 不许静默跳过。同步: §2 计划卡加「Screenshot-green cells」必填行; references/verdicts.md 的 `PASS · measured` 加成联调前置条件, `PASS · reasoned` 对联调单元不适用。
  理由: 本工作区多次出现「单测/日志绿, 但真机上功能没通」的交付 (前端改了接口未接线、后端改了没进包), 截图是唯一能同时证明「数据来自后端」与「界面真的呈现」的证据。
- v71 S2: entry slimmed; §0/§1/§1b → depth-ladder.md, §1d/§1e → screenshots.md, §2 → test-plan-card.md + evidence-runner.md, §3 → independence.md, §6 → findings.md, §8 → developer-side.md, §4b full → stop-rules.md (verbatim moves).
