# neuron-looper-harness

一套自驱开发循环的 agent skill 家族：把「一句需求」变成「一次落地的提交」，中间的接地、判断、实现、测试、评审、回写全部有章可循，人只在闸口上确认。

卖点是**词条觉醒系统**（Term Awakening System）。开发过程用词条约束住说法，让人和 AI 大模型始终讲同一套话。Spec 和代码都指向这些词条，不再各写一份定义，口径也不会越做越跑偏。

这里收录的是 **12 个通用件**——不绑定任何具体业务仓库。v71 起通用规则集中在 `neuron-looper-core`（milestone 共享核心）与 `neuron-looper-brainstorm`（通用决策法）。各项目自己的 `<prefix>-looper-milestone`、`<prefix>-brainstorm`、`<prefix>-testcase` 是只放项目路由与项目事实的薄实例，由 `neuron-looper-initialize` 在项目里现场生成，不在本仓。

[English](README.md) · [变更记录](CHANGELOG.md) · [许可证](LICENSE) · <https://github.com/duliunet/neuron-looper-harness>

版本以 `neuron-looper-core` 标题里的 `(vNN)` 为准。实例 `references/project.md` 的 `core_min` 写它要求的最低 core 版本，core 缺失或过旧即停。

## 词条觉醒系统

**「觉醒」是比喻。** 词条不会自己进表，模型也不能自行加行。讨论或施工里冒出来的概念，先写入候选表（`候选与不收`），状态是 `待问`。入场时还会扫描尚未登记的旧 spec，把已经在用、表上没有的概念放进同一张候选表。然后由你四选一：

- **收** — 按建议的名称、定义、父词和类别收下
- **改** — 你改其中某个字段
- **不收** — 记下这次拒绝，除非你再提起，否则不再问
- **以后再问** — 留在候选里

只有你的回答才能把一行写入、修改或退役。来源栏记的就是这次回答的坐标。独立评审不参与词条入表，只发生在代码写完之后。

这张表叫项目的**基因表**，比任何一份 spec 都活得长。

| 这一步 | 实际规则在哪 |
|---|---|
| 唯一源头 | `<prefix>-looper-milestone/references/<prefix>.genome.md`（尚未改名的实例仍可能叫 `terms.md`） |
| 规则全文 | `skills/neuron-looper-core/references/term-pointers.md` |
| 闸门脚本 | `skills/neuron-looper-core/scripts/term-gate.sh` |
| 空表从哪来 | `initialize` 生成实例时拷入 `references/skeleton/genome.md`。根词一条条问你，点头才有第一行 |

进表之后冻结，别处只引用、不许另写一套：

- Spec 把自己用到的行**整行照抄**进开头的「术语与口径」一节（列是 `ID · Term · Definition · Decision method · Thresholds · Source · Status`）。正文只用**普通名字**，章节写「依据：」，开发计划有「依据术语」列。
- 面向人的文字（对话、状态汇报、问询、摘要、评审报告）只用普通名字，不写编号，也不写「名字 + 括号里的编号」。
- 编号只作内部索引：基因表（以及 spec 照抄的那张表）、代码里定义处和复写处的 `see Txx`，以及给工具看的提交尾注 `Terms: T03,T05`。

改口径要在**同一趟**里收干净：改基因表、改 spec 目录里所有还在用旧说法的文件（在办的重写；已收口或整份被取代的，重写或打一行 `superseded → …` 标）、改项目指定的钉死规则文件（如果有）、改 README 里讲它的那一节。落地的人负责收干净，对面只核对（评审不得代改 spec 来勾这项）。切片出口的 `supersede✓` 表示旧说法未收口的命中数是 0。被改词条的下游先标 `待复核`，直到你再确认。

`term-gate.sh` 在讨论面板、开干和评审闸门时运行。Spec 里再写一遍定义而不引用名字，闸门就失败。记录里的 `term-gate: PASS` 到后面的闸门要再核一遍，不能沿用上次的结果。无头定时巡检不扫描、也不问词条。词条改动当场收干净，不走经验、架构笔记和 README 历史那种「每片先记一行、里程碑再合并」的文档节奏。

```
讨论 / 施工里冒出概念
        │
        ▼
   候选与不收（待问）
        │
        ▼
   问你四选一：收 / 改 / 不收 / 以后再问
   （模型可以建议，不许自己加行）
        │ 收
        ▼
   基因表 = 唯一源头
   <prefix>.genome.md  （尚未升级的实例仍可能叫 terms.md）
        │
        ├─ spec 开头「术语与口径」整行照抄
        ├─ 正文、汇报只用普通名字，并写「依据：」
        ├─ 开发计划有「依据术语」列
        └─ 代码写 see Txx；提交可带 Terms: 尾注
        │
        ▼
   改口径：一趟改表 + 所有还在用旧说法的 spec
           + 钉死的规则文件（如果项目指定了）+ README
   落地的人收干净，对面只核对
   切片出口 supersede✓：旧说法未收口命中数 → 0
   被改词条的下游先标「待复核」，直到你再确认
```

## 一轮完整流程

词条管住说法。项目实例就位之后，循环本身是：

1. **目标卡** — 每次调用先写「目标 · 完成标准 · 类型 · 不做」，再进施工闸门。
2. **Brainstorm** — 讨论道 Gate 0：该不该改、改成什么。六问、否决庭、输出契约。不写代码。
3. **Spec** — 薄切片 spec，含自己用到的词条整行照抄进「术语与口径」。
4. **测试** — engineering 先写或先跑测试；里程碑 Gate 2 由 `testify` 按风险定档、写测试计划卡，再交给项目的冒烟 skill。
5. **实现** — 优先外科手术式修改，能复用框架就复用。任何仓库改动都走 `neuron-looper-engineering`。
6. **独立评审** — 只发生在代码写完之后，不参与词条入表。单独的会话审 diff，主线程先问你再动手改。
7. **提交 / SHIP** — 测试绿、切片出口清单，以及用到基因表时的 `Terms:` 尾注。推送是之后单独确认的一步。
8. **蒸馏** — 能改写成规则的教训写回通用件；还点名事故的，留在项目实例的判例里。

**谁调用谁**

![谁调用谁](docs/looper-flow-A.png)

**一轮生命周期**

![一轮生命周期](docs/looper-flow-B.png)

两张图都是 Remotion 渲染的静态帧，图源在 `docs/diagrams/src/LooperFlow.tsx`。改图改 TSX 再重渲染（命令见 `docs/diagrams/README.md`），不要手改 PNG。

落到项目里，入口是生成出来的 `<prefix>-looper-milestone`。它把每轮分到管理、讨论或施工道，并串起四道闸。典型的施工：harness 先写目标卡、扫一遍以前同主题的结论记录 → `bg-memory` 重建全景 → 你确认需求重述和「开不开庭」→ `engineering`（测 → 改 → 独立评审 → SHIP）跑到全绿（里程碑 Gate 1）→ Gate 2 `testify` + 冒烟 → Gate 3 → 回写。

一轮里需要人拍板的只有四处：开工面板、长跑点火签字、Gate 3 判红且指向设计、要动你钉过的哲学。其余默认自驱。

## 十二个件各自干什么

```
                    ┌──────────────────────┐
   任务来源  ───────►│  neuron-looper-gitlab │  从 GitLab issue 拉任务
   (可选)           └──────────┬───────────┘  变成任务队列
                               │ ★显式调用
                               ▼
   一句需求 ────────►┌──────────────────────┐
                    │ neuron-looper-harness │  核心入口：编排管线
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
      ┌───────────────┐  ┌──────────┐   ┌──────────────┐
      │ bg-memory     │  │  crew    │   │ engineering  │
      │ 阶段1：接地    │  │ debate 模式│   │ 测→改→独立审  │
      │ 重建模块全景   │  │ 验证法庭  │   │ →SHIP 交绿    │
      └───────────────┘  └──────────┘   └──────┬───────┘
                                               │ 交绿后（评审已过）
                                               ▼
                                        ┌──────────────┐
                                        │   testify    │
                                        │ Gate2 定档+冒烟│
                                        └──────────────┘

   neuron-looper-pm          想法模糊时先进场：真实需求、2–3 个方向和原型图；不否决、不写代码
   neuron-looper-crew        仅当本轮你开口时才编队：派工 / 交叉验证 / 对辩
   neuron-looper-testify     每片 Gate 2：定档并写测试计划卡
   neuron-looper-debug       跨机器、进程或桌面会话取证
   neuron-looper-manager     只能由你手动开、列、停会话循环和本机定时
   neuron-looper-initialize  生成或升级项目的薄实例
```

| Skill | 定位 | 一句话 |
|---|---|---|
| **core** | milestone 共享核心 | 所有 `<prefix>-looper-milestone` 薄实例先调入它：管理 / 讨论 / 施工三道路由、spec-control、阶段链、四道闸、交付、纪律、编队与工单约定。入口只放精简版，细则在 `references/*-detail.md`。 |
| **brainstorm** | 通用决策法 | 讨论道 Gate 0「该不该改」：目标与计划、否决与代价、输出契约。各项目 `<prefix>-brainstorm` 只带 `references/project-lens.md`。 |
| **harness** | 核心入口 | 先写目标卡（目标 · 完成标准 · 类型 · 不做）→ 按类型接地 → 裁决要不要开庭 → 按工作类型分流（代码交 engineering；设计 / 运维 / 调研 / 文档在主线程）→ 对照完成标准验收 → 写「▶ 结论记录」。档位、证据分流、git 巡检和七轮诊断上限见它的 references。 |
| **bg-memory** | 阶段 1 · 接地 | 重建模块全景（在仓库哪、内部数据流、进度路线），并与架构笔记对账，标出漂移。 |
| **engineering** | 工程循环 | 测 → 改（优先外科手术式；能复用框架则复用）→ 独立 code-review → SHIP。任何仓库改动都走本循环，一行修复也不例外。 |
| **pm** | 讨论态引子 | 想法说不清时先进场：挖出真实需求、边界，发散 2–3 个方向加 1 个激进方向，每个方向配一张原型静帧。产出需求确认单写进 spec。不投否决票、不写代码。 |
| **initialize** | 骨架生成器 | 为项目生成或升级 `<prefix>-looper-milestone`、`<prefix>-brainstorm`、`<prefix>-testcase`。v71 起生成薄实例（SKILL ≤ 60 行），通用规则不复制。另带可选的 OpenCode 安装器 `install-goal-cron.sh`。 |
| **gitlab** | 任务源适配 | 解析凭据、列 issue、选一个、路由给所属 milestone。自身从不写业务代码。 |
| **testify** | 测试经济学 | 每个切片 Gate 2 的第一步：按改动风险定测试档位、写测试计划卡，再交给项目的冒烟 skill。 |
| **debug** | testify 执行延伸 | 诊断或验证要跨机器、进程或桌面会话时进场。项目配方留在项目里。 |
| **crew** | 编队派工 | 仅当本轮你开口时才进。先写互不重叠的认领，再并发拉起分身。不减任何一道闸。三种模式：派工、交叉验证、对辩。 |
| **manager** | 定时与派单 | 只能由你手动触发。开 / 列 / 停本会话循环或本机定时。每轮只做分诊和回写，不写产品代码，也不跑 harness。 |

## 三条铁律（贯穿全家族）

1. **先接地再判断** —— 任何裁决、动议、重述都不能凭印象写，必须建立在实时全景之上。
2. **法庭只读** —— 评审阶段没人可以改文件，实现是开庭之后的独立阶段。
3. **矛盾即动议** —— 两个权威来源在可核查事实上打架时，禁止「和稀泥」编一个让双方都成立的解释，也禁止默默选边。冻结、点名、查溯源、自行开庭、改正败方。

## 上手前提

这套东西不是装上就能跑，缺一样都会在半路卡住：

| 前提 | 具体要求 | 缺了会怎样 |
|---|---|---|
| **支持 Skill 工具的 agent** | OpenCode；见下节安装 | 只能当文档看，skill 调不起来 |
| **工作区目录约定** | spec → `docs/<前缀>/`；归档 → `docs/<前缀>/archive/`；难再生证据 → `runs/<前缀>/`；可再生物 → `$HOME/tmp/<purpose>`；架构笔记 → 代码仓 `docs/architecture/`。总表见 `skills/neuron-looper-harness/references/workspace-layout.md` | 阶段 0 找不到在办 spec，或证据写错位置 |
| **一个 git 代码仓** | Stage 2 先 `git pull` 再钉基线；SHIP 要全量 push | 基线是伪造坐标，判决没有对照物 |
| **每轮注入插件（可选，推荐）** | OpenCode 全局插件目录里有适配器或 goal/cron 包 | 不会阻塞，但断点续跑与施工自检各少一道保险 |
| **Gate 2 的冒烟底座** | 每个项目自己的冒烟 skill（真实链路打一次）；纯注释 / 文档改动可只靠编译绿 | 施工态过不了 Gate 2 |

另外建议在 agent 的全局指令文件 `AGENTS.md` 里写三件事：输出语言、环境红线（哪些主机不许碰）、提交纪律。系列里「用简体中文输出」就是引用这条约定——你没写，它就按模型默认语言来。

## 安装

OpenCode 自动发现这些位置（按作用域）：

| 作用域 | 路径 |
|---|---|
| 全局 | `~/.config/opencode/skills/` |
| 项目 | `<项目>/.opencode/skills/` |
| 兼容 | `~/.agents/skills/`（以及项目内同名目录） |

最省事的装法（全局）：

```bash
git clone https://github.com/duliunet/neuron-looper-harness.git ~/src/neuron-looper-harness
mkdir -p ~/.config/opencode/skills
cp -r ~/src/neuron-looper-harness/skills/* ~/.config/opencode/skills/
ls ~/.config/opencode/skills | wc -l
# → 12   （少一个说明 cp 的源路径写错了）
```

若技能根目录尚不存在，也可以直接链接，改一处两边都生效：

```bash
ln -s ~/src/neuron-looper-harness/skills ~/.config/opencode/skills
```

### 装 hook（可选，推荐）

上面装的是「知识」，这一步装的是「每轮提醒」：全局插件在每次请求里追加入场包（状态头 + 当前切片卡 + ⏳），并只在真正跑 milestone 的会话里每 30 次工具调用提醒一次自检。

```bash
# 先看计划，再落地
skills/neuron-looper-initialize/scripts/install-goal-cron.sh
skills/neuron-looper-initialize/scripts/install-goal-cron.sh --yes
```

- 只支持 OpenCode；其他 agent 会明确 `SKIP`，不假装成功。
- 装完重启 OpenCode 才生效，`--verify-only` 随时体检。
- 已有别的每轮注入插件时安装器直接拒绝（避免注入两份）。

本仓的 `scripts/test-all.sh` 会跑 JavaScript 单测、spec-lock 测试、家族检查和 shell 语法检查。

## 首次生成（initialize）

装完通用件还没有入口——入口是 `initialize` 给你的项目现场生成的三件套。它只问三个问题，答案决定生成质量：

| 问 | 答什么 | 答不出来 |
|---|---|---|
| 编译绿 ≠ 什么绿？（Gate 3 判什么） | 量化 = 回测 A/B；服务 = 压测；协议 = 互操作；前端 = E2E + 视觉回归 | 不生成——直接用 `neuron-looper-engineering` 就够 |
| 判决产物长什么样？ | 判据读哪些数字、按什么维度归因 | 只能落空槽，之后每轮都得补 |
| spec 放哪、有哪些兄弟 skill、哪个是 brainstorm？ | 定 Stage 0 装载路径与回写清单 | 缺 `<prefix>-brainstorm` 时会先生成它 |

生成结果 = `<前缀>-looper-milestone`（路由）+ `<前缀>-brainstorm`（讨论态否决庭）+ `<前缀>-testcase`（用例库）。判例区刻意留空，靠后面每轮的判决写回。

装完先跑一次探针，确认这台机器齐了：

```bash
skills/neuron-looper-initialize/scripts/machine-probe.sh -w <工作区> --prefix <前缀> --repos "<仓1> <仓2>"
# → 逐行 OK / WARN / FAIL，末行 summary: fail=<n> warn=<n>
#   fail 必须为 0；warn 常见于「还没有 .active-spec 指针」或「插件缺件」
```

探针之后把「这台机器」也记下来：把 `Machine`、`Harness hook`、`Goals`、`Toolchain` 四行写进实例的 `repo-map.md`。换机器时按 `skills/neuron-looper-initialize/references/machine-migration.md` 的顺序重放。

## 怎么用

全部为手动调用——skill 不走斜杠命令，直接说话即可（模型按 description 命中后调入）：

```
用 neuron-looper-harness 给 X 模块加个 Y 功能
帮我回忆一下调度器这块怎么设计的          （命中 bg-memory）
我有个模糊的想法，帮我理一理              （命中 pm）
给 myproject 生成一个 looper              （命中 initialize）
看看有什么任务                            （命中 gitlab）
```

也可以显式点名：`@neuron-looper-pm 我有个模糊的想法`。

`/goal`、`/loop` 这类斜杠命令由可选的工作区插件注册，不属于本 skill 家族。`/neuron-looper-xxx` 这种写法在 OpenCode 里不是 skill 调用。是否开分身只由你本轮决定——「这看着能并行」不算授权。`manager` 只能由你触发。

### 日常操作（说这些话就行）

入口只有一个：`<前缀>-looper-milestone`。它自己判断本轮落哪一态。

| 你说 | 落到哪一态 | 会发生什么 |
|---|---|---|
| 「这个想法值不值得做」 | 讨论态 | PM 出方向图 → 六问否决庭 → 写 spec（目标 / 假设 / 证伪判据 / 可开工项）→ 交接面板 |
| 「开干」（spec 已施工中且可开工） | 施工态 | 切片 spec → pull 钉基线 → harness 奠基 → engineering（改码 + 独立评审）→ Gate 1 → Gate 2 testify/冒烟 → Gate 3 → SHIP |
| 「收一下 / 停在这 / 开新 session」 | 任意 | 收语料 + 重写状态头 + git 巡检 + 一屏交接卡；spec 留在在办 |
| 「收口」 | 里程碑收尾 | 措辞扫描到 0 → 写「▶ 结论记录」→ 置已收口 |
| 「归档」 | 已收口且全文无待答 | 移入 archive，之后只读 |
| 「开编队做 #1 #2」 | 执行风格，不是新车道 | 认领不重叠 → 并发起后台分身 → 主线程逐单复核 |
| 定时巡检 | 管理态（首行 `[manager-tick]`） | 只做分诊 / 派单 / 状态回写，不写产品代码、不调 harness |

施工态里每 30 次工具调用会收到一次 `[checkpoint N]` 自检（目标是否漂 / 是否连撞 / 是否重复动作）——只在显式调用过 milestone 的会话里出现，普通会话不会被打断。

## 生成物的抽屉

这些文件生成在**项目里**，不进本仓：

| 文件 | 装什么 | 提交吗 |
|---|---|---|
| `references/case-law.md` | 本项目的判例 | 进项目仓，不进本仓 |
| `references/repo-map.md` | 运行时坐标、机器记录行 | 进项目仓，不进本仓 |
| `references/gitlab.md` | 本项目的工单仓、标题形状、标签、凭据位置 | 进项目仓，不进本仓 |
| `references/<prefix>.genome.md` | 本项目的基因表 | 进项目仓，不进本仓 |

一条教训要进通用的 `SKILL.md`（或 `neuron-looper-core`），必须先改写到不点名符号、不讲事故也成立；写不脱证据的，就还是判例。所以分享一个 milestone 时只带 `SKILL.md` + `references/project.md`，并让对方装同版本或更高的 `neuron-looper-core`。其余项目文件不带。

通用件里不放任何部署事实。每个项目的具体信息都放在它自己的 `<prefix>-looper-milestone/references/` 下。不是某个项目独有的代码写法，统一放在 `neuron-looper-engineering/references/code-conventions.md`。

## 语言约定

skill 文件正文、触发词、引用裁决一律英文（对模型更稳，也便于外传）；中文只出现在写进 spec / 笔记 / README / 工单再被 grep 回来的**产物模板**里（如 `🏗 奠基记录` 行、spec 状态词）。运行时对用户的输出默认简体中文，以 `AGENTS.md` 里的约定为准。

## 许可证

按 [Apache License 2.0](LICENSE) 授权。
