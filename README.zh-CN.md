<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-zh-dark.svg">
    <img src="docs/assets/banner-zh-light.svg" alt="neuron-looper-harness — 自驱开发循环，用同一套词条把人和模型对齐" width="900">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue.svg" alt="许可证：Apache 2.0"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-v1.2-informational.svg" alt="版本 v1.2"></a>
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="欢迎拉取请求">
</p>

<p align="center">
  <a href="README.md">English</a>
  ·
  <a href="CHANGELOG.md">变更记录</a>
  ·
  <a href="LICENSE">许可证</a>
  ·
  <a href="https://github.com/duliunet/neuron-looper-harness">GitHub</a>
</p>

# neuron-looper-harness

一套自驱开发循环的 agent skill 家族：把「一句需求」变成「一次落地的提交」，中间的接地、判断、实现、测试、评审、回写全部有章可循，人只在闸口上确认。

卖点是**词条觉醒系统**（Term Awakening System）。开发过程用词条约束住说法，让人和 AI 大模型始终讲同一套话。Spec 和代码都指向这些词条，不再各写一份定义，口径也不会越做越跑偏。

这里收录的是 **12 个通用件**——不绑定任何具体业务仓库。v71 起通用规则集中在 `neuron-looper-core`（milestone 共享核心）与 `neuron-looper-brainstorm`（通用决策法）。各项目自己的 `<prefix>-looper-milestone`、`<prefix>-brainstorm`、`<prefix>-testcase` 是只放项目路由与项目事实的薄实例，由 `neuron-looper-initialize` 在项目里现场生成，不在本仓。

neuron-looper-harness 靠提示词运转，技能和清单就是框架本身。仓库里带几个可选的辅助脚本（只用 Python 3 标准库）：给词条表打分、并输出基因对齐结论的 `term-gate.py`，回执检查脚本 `receipt-check.py`，多会话共用工作区时才用的咨询性 spec 锁 `spec-lock.py`，以及只读的 worktree / 临时目录盘点脚本 `workspace-hygiene.py`。另外还有一个可选的 OpenCode 插件 `opencode-context` 2.3.0。

对外发布版本是 **v1.2**。内部骨架版本以 `neuron-looper-core` 标题里的 `(vNN)` 为准，本版是 `(v80)`。新 spec 的状态头还要带一行 `receipt-schema: v81`。v1.1 之后的 harness 规则修订为 v83–v83d。

**v1.1 之后的变化**（对外 v1.2）：

- **基因优先推理**：每条车道（含快速通道和 bugfix）的 Gate 1 都要写四行 `genome_seed`（命中的行 · 谱系 · 影响面 · spec 与基因表的关系）；Gate 2 交接开头整行照抄这些行（「Genome Slice」）；engineering 在写切片 spec 和每次改码前写 `long-term:` / `short-term:` 两行对齐声明；代码评审新增「基因组忠实度」维度（偏离基因表即阻断）。讨论中的需求与基因表某行冲突时，先停下问你：改基因行，还是调整需求。
- **旧 spec 漂移**：引用或重开的旧 spec，先和当前基因表对一遍再用它的说法；基因行变更时不改写已收口或已归档的 spec。
- **截图出口闸**：改了可见界面的切片，要在自己的出口报告里写真实设备截图路径（或你认可的 `screenshot_gap`），逐片写，批量也不例外；模型能看图时，先把截图读进会话、看过再勾 `screenshot✓`。`receipt-check.py` 会扫每条切片记录，不再只看 `gate2-record` 块。
- **自动档剩余估算**：【自动档】不问你就进入下一片之前，先打一个【剩余估算】块（还剩几片 · 编号与名称 · 大致工作量或时间）。
- **每次汇报带设计与对齐**：每次进展汇报和确认请示都带 2–4 行短句：在做什么、怎么做，以及是否仍对齐已定目标。不允许只问「下一步？」或「开工？」。

实例 `references/project.md` 的 `core_min` 写它要求的最低 core 版本，core 缺失或过旧即停。

## 目录

- [为什么要有共同词表](#为什么要有共同词表)
- [词条觉醒系统](#词条觉醒系统)
- [一轮完整流程](#一轮完整流程)
- [十二个件各自干什么](#十二个件各自干什么)
- [这套东西给你什么](#这套东西给你什么)
- [三条铁律](#三条铁律贯穿全家族)
- [上手前提](#上手前提)
- [安装](#安装)
- [首次生成](#首次生成initialize)
- [怎么用](#怎么用)
- [生成物的抽屉](#生成物的抽屉)
- [语言约定](#语言约定)
- [常见问题](#常见问题)
- [参与贡献](#参与贡献)
- [许可证](#许可证)

## 为什么要有共同词表

没有基因表时，同一个意思常常在每个文件里换成另一种说法。下面是一个虚构的小例子：

**之前**——三个文件，三种说法，没有共同判法：

> Spec：「请求过一会儿再重试。」<br>
> 代码：`sleep(30)`，没人写 30 是什么。<br>
> 评审：「SLA 窗口有点紧。」

然后问你，你对模型建议的词条选了**收**（`accept`）。

**之后**——一行冻结，别处都指向它：

> 基因表 T12：**请求时限** — 墙钟到期后请求失败且不重试。判法：在调用方计时。阈值：按 RPC 设定。来源：开工面板上你的回答。<br>
> Spec 把这一行**整行照抄**进「术语与口径」（`Terms & definitions`）。正文只写「请求时限」，并写「依据：请求时限」。<br>
> 代码：`const deadline = 30_000 // see T12`<br>
> 提交尾注：`Terms: T12`

「觉醒」的全部意思就是：先列入候选，由你拍板，这一行成为唯一源头。

## 词条觉醒系统

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/term-awakening-zh-dark.svg">
    <img src="docs/assets/term-awakening-zh-light.svg" alt="词条觉醒流程：概念进入候选，由你四选一（收 / 改 / 不收 / 以后再问）；收下后写入基因表；spec 整行照抄；代码和提交引用；切片出口检查旧说法是否清零。" width="900">
  </picture>
</p>

**「觉醒」是比喻。** 词条不会自己进表，模型也不能自行加行。讨论或施工里冒出来的概念，先写入候选表（`候选与不收` / `Candidates & rejected`），状态是 `待问`（`pending`）。入场时还会扫描尚未登记的旧 spec，把已经在用、表上没有的概念放进同一张候选表。然后由你四选一（中英文是同一选项，见[语言约定](#语言约定)）：

- **收**（`accept`）— 按建议的名称、定义、父词和类别收下
- **改**（`edit`；`change` 也可以）— 你改其中某个字段
- **不收**（`reject`）— 记下这次拒绝，除非你再提起，否则不再问
- **以后再问**（`later`）— 留在候选里

只有你的回答才能把一行写入、修改或退役。来源栏记的就是这次回答的坐标。独立评审不参与词条入表，只发生在代码写完之后。

这张表叫项目的**基因表**，比任何一份 spec 都活得长。

| 这一步 | 实际规则在哪 |
|---|---|
| 唯一源头 | `<prefix>-looper-milestone/references/<prefix>.genome.md`（尚未改名的实例仍可能叫 `terms.md`） |
| 规则（全文：`term-pointers-detail.md`） | `skills/neuron-looper-core/references/term-pointers.md` |
| 语言与别名 | `skills/neuron-looper-core/references/language.md` |
| 闸门脚本 | `skills/neuron-looper-core/scripts/term-gate.py` |
| 空表从哪来 | `initialize` 生成实例时拷入 `references/skeleton/genome.md`。根词一条条问你，点头才有第一行 |

进表之后冻结，别处只引用：

- Spec 把用到的行**整行照抄**进「术语与口径」（`Terms & definitions`）；正文按名字或编号引用，章节写「依据：」（`Basis:`），开发计划有「依据术语」（`Basis terms`）列。
- 跟用户说话只用普通名字加一句解释，不写光秃秃的编号，也不写「名字 + 括号里的编号」；编号只留在基因表、spec、代码注释 `see Txx` 和提交尾注 `Terms: T03,T05` 里。
- 改口径由落地的人**同一趟**收干净：基因表、所有还用旧说法的在办 spec（已收口或已归档的 spec 保留当时的说法，重开时再核对）、项目指定的钉死规则文件（如果有）、README。下游先标 `待复核`（`reconfirm`）直到你再确认；切片出口的 `supersede✓` 表示旧说法清零。

`term-gate.py` 在讨论面板、开干和评审闸门时运行。Spec 里重写定义而不引用就失败；记录里的 PASS 到后面的闸门要再核。无头定时巡检不扫描、也不问词条。

## 一轮完整流程

词条管住说法。项目实例就位之后，循环本身是：

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-zh-dark.svg">
    <img src="docs/assets/pipeline-zh-light.svg" alt="开发流程：spec、测试、实现、评审、提交、蒸馏。" width="900">
  </picture>
</p>

1. **目标卡** — 先在 spec 写「目标 · 完成标准 · 类型 · 不做」，再进施工闸门。
2. **Brainstorm** — 讨论道 Gate 0：六问、否决庭、输出契约；不写代码。
3. **Spec** — 薄切片 spec，带整行照抄的词条表。第一次「开干」之前，spec 要过一次独立 spec 评审（`neuron-looper-harness/references/spec-review.md`）；切片全是 tweak 的 spec，以及只改措辞 / 配置的 spec 不在范围内（`spec-review: n/a`）。
4. **测试** — 先写或先跑测试；里程碑 Gate 2 强制调入 `neuron-looper-testify`：`engineering` 返回全绿后，下一个调用就是 `Skill(neuron-looper-testify)`，由它按风险定档，再交给项目的冒烟 skill。Gate 2 只有在这次真实调用成立、且只读回执检查 `skills/neuron-looper-harness/scripts/receipt-check.py <spec> --phase` 无误时才算关闭。
5. **实现** — 外科手术式修改、优先复用，一律走 `neuron-looper-engineering`。
6. **独立评审** — 先假定一定有 bug，列出最可能藏 bug 的方向问你（按这些审、跳过评审，或自己写）；再由单独的会话审 diff，主线程先问你再动手改。
7. **提交 / SHIP** — 测试绿、切片出口清单（改了可见界面的切片单列一行 `screenshot`）、引用了基因行时加 `Terms:` 尾注；推送是之后单独确认的一步。
8. **蒸馏** — 能写成规则的教训回写通用件；点名事故的判例留在项目实例。

**阶段行（v79）。** spec 状态头有两个字段：`状态`（生命周期）和 `阶段`（v79 新增）。当前阶段只填一个：`brainstorm` → `spec` → `engineering` → `testify` → `gates` → `ship` → `close`。它指向下一份产物，但本身不证明某个阶段已经跑过。独立评审不过、testify / 冒烟判红或 Gate 3 判红时，`阶段` 退回 `engineering`。`阶段` 缺失或取值不明时：写 `阶段: brainstorm`，回到讨论道重来。`receipt-check.py --phase` 检查这条阶段链和每个阶段需要的卡，其中包括轻量的 `gate3` 卡（`verdict` · `gear` · `coordinate`）：`阶段: ship` 需要 `gate3` 为 pass，文档 / 配置 / tweak 的捷径除外。新 spec 带 `receipt-schema: v81`；没有这一行、且文件名日期早于 2026-12-08 的 spec 算旧 spec，只给警告。可选插件 2.3.0 会渲染阶段行，阶段缺失或不明时渲染重启提示行。

落到项目里，入口是生成出来的 `<prefix>-looper-milestone`：它把每轮分到管理、讨论或施工道，并串起四道闸（施工：目标卡 → `bg-memory` 全景 → 你确认需求重述 → `engineering` 跑到全绿，Gate 1 → Gate 2 `testify` + 冒烟，由 `receipt-check.py --phase` 检查 → Gate 3 `gate3` 卡 → 回写）。

一轮里需要人拍板的只有四处：开工面板、长跑点火签字、Gate 3 判红且指向设计、要动你钉过的哲学。其余默认自驱。

**更细的图**（谁调用谁，以及从一句话到可回忆结论的一轮）。下面两张是手写 SVG，中文标注，风格与上面的插图一致。

**谁调用谁**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/who-calls-whom-zh-dark.svg">
    <img src="docs/assets/who-calls-whom-zh-light.svg" alt="谁调用谁：用户一句话、可选的 GitLab issue 或定时 tick 进入编排层（项目 milestone、harness、可选 brainstorm），再进入阶段件（bg-memory、可选 debate、engineering、testify、冒烟底座、testcase），最后是控制面与回写。" width="900">
  </picture>
</p>

**一轮生命周期**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/round-lifecycle-zh-dark.svg">
    <img src="docs/assets/round-lifecycle-zh-light.svg" alt="一轮生命周期：讨论态只写 spec，施工态每片过闸再提交，收口把结论写回给下一轮回忆。" width="900">
  </picture>
</p>

## 十二个件各自干什么

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/skill-family-zh-dark.svg">
    <img src="docs/assets/skill-family-zh-light.svg" alt="技能家族关系：十二个通用件，虚线是项目里生成的薄实例。" width="900">
  </picture>
</p>

| Skill | 定位 | 一句话 |
|---|---|---|
| **core** | milestone 共享核心 | 所有 `<prefix>-looper-milestone` 薄实例先调入它：管理 / 讨论 / 施工三道路由、spec-control、阶段链、四道闸、交付、纪律、编队与工单约定。入口只放精简版，细则在 `references/*-detail.md`。 |
| **brainstorm** | 通用决策法 | 讨论道 Gate 0「该不该改」：目标与计划、否决与代价、输出契约。各项目 `<prefix>-brainstorm` 只带 `references/project-lens.md`。 |
| **harness** | 核心入口 | 先写目标卡（目标 · 完成标准 · 类型 · 不做）→ 基因种子 → 按类型接地 → 裁决要不要开庭 → 按工作类型分流（代码交 engineering；设计 / 运维 / 调研 / 文档在主线程）→ 对照完成标准验收 → 写「▶ 结论记录」。进场先跑基因对齐预检（把一行 `Genome alignment:` 抄进状态头）。档位、spec 评审、证据分流、git 巡检和七轮诊断上限见它的 references。它的汇报和请示都带「设计 + 对齐」两行。 |
| **bg-memory** | 阶段 1 · 接地 | 重建模块全景（在仓库哪、内部数据流、进度路线），并与架构笔记对账，标出漂移。 |
| **engineering** | 工程循环 | 测 → 改（优先外科手术式；能复用框架则复用）→ 独立 code-review（含基因组忠实度）→ SHIP。任何仓库改动都走本循环，一行修复也不例外。 |
| **pm** | 讨论态引子 | 想法说不清时先进场：挖出真实需求、边界，发散 2–3 个方向加 1 个激进方向，每个方向配一张原型静帧。产出需求确认单写进 spec。不投否决票、不写代码。 |
| **initialize** | 骨架生成器 | 为项目生成或升级 `<prefix>-looper-milestone`、`<prefix>-brainstorm`、`<prefix>-testcase`。v71 起生成薄实例（SKILL ≤ 60 行），通用规则不复制。另附可选 OpenCode 插件的手动安装步骤（不带安装脚本）。 |
| **gitlab** | 任务源适配 | 解析凭据、列 issue、选一个、路由给所属 milestone。自身从不写业务代码。 |
| **testify** | 测试经济学 | 每个切片 Gate 2 强制的第一个调用：按改动风险定测试档位、写测试计划卡、写明证据档（`real` 真机截图——模型能看图时要读进会话看过，或 `diagram` 图 + 测试结果），再交给项目的冒烟 skill。它的回执由 `receipt-check.py --phase` 检查。 |
| **debug** | testify 执行延伸 | 诊断或验证要跨机器、进程或桌面会话时进场。`gate2` 的冒烟配方点名远端节点（`remote_node`）时自动触发（`debug✓@<coordinate>` 或 `debug n/a: <reason>`）。项目配方留在项目里。 |
| **crew** | 编队派工 | 一种执行风格，不是一道闸。一批 ≥ 3 个相互独立的 issue 会自动触发它（`goal-card.batch`；`crew✓@<coordinate>` 或 `crew n/a: <reason>`，由 `receipt-check.py --phase` 检查）。先写互不重叠的认领，再并发拉起分身。不减任何一道闸。三种模式：派工、交叉验证、对辩。 |
| **manager** | 定时与派单 | 只能由你手动触发。开 / 列 / 停本会话循环或本机定时。每轮只做分诊和回写，不写产品代码，也不跑 harness。 |

## 这套东西给你什么

| | | |
|---|---|---|
| **同一套词** | **能回看的闸口** | **薄的项目实例** |
| 只有你点头，词条才进表。Spec 整行照抄，代码用 `see Txx` 指回来。 | 目标卡、评审、测试和回写都写在纸面上。人只在闸口确认，不必每步都问。 | 通用规则留在本仓。`initialize` 在*你的*仓库里生成短路由，不会把业务事实拷回来。 |
| **代码写完再独立审** | **测试经济学** | **可选的 OpenCode hook** |
| 词条入表不开评审庭。diff 出来之后，另开一个会话审。 | `testify` 按风险定档，再交给项目自己的冒烟 skill。 | 每轮提醒一次；只在真正跑 milestone 的会话里，每 30 次工具调用自检一次。 |
| **成批自动编队** | **不绑具体业务** | **Apache-2.0** |
| 一批 ≥ 3 个相互独立的 issue 会自动触发编队。派工、交叉验证或对辩，不减闸。 | 通用件里没有产品名、主机或公司身份。 | 按 [Apache License 2.0](LICENSE) 使用、修改和再分发。 |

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
| **每轮注入插件（可选，推荐）** | OpenCode 全局插件目录里有 `opencode-context` 包（见「装 hook」） | 不会阻塞，但状态头 / 压缩恢复要靠文字规则；自动的 `[checkpoint N]` 需要插件（不装时仍按文字规则做自检），且不会自动续期或释放 spec 锁 |
| **Gate 2 的冒烟底座** | 每个项目自己的冒烟 skill（真实链路打一次）；纯注释 / 文档改动可只靠编译绿 | 施工态过不了 Gate 2 |

另外建议在 agent 的全局指令文件 `AGENTS.md` 里写三件事：输出语言、环境红线（哪些主机不许碰）、提交纪律。系列的输出语言就跟这条约定走——你没写，它就按模型默认语言来。若本轮你在用另一种语言，回答和新写的 spec 跟本轮语言走（见[语言约定](#语言约定)）。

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

可选的 `opencode-context` 插件（2.3.0）只用于 OpenCode。它每轮注入进场包（状态头、当前切片卡、待你决定），加入阶段行（`阶段: <阶段> · 下一产物 · 参考`，v79）和每次请求一行的 `Genome alignment:`（2.2.0），`阶段` 缺失或不明时渲染重启提示行（2.3.0），在上下文压缩后补一条一次性提醒，在 milestone 会话里发出 `[checkpoint N]` 自检，并续期或释放本会话的咨询性 spec 锁。不装它时，harness 仍按文字规则运行；目标续跑和定时调度已改用 OpenCode 自带的 `/goal` 与 `/automation`；复制步骤见 `skills/neuron-looper-harness/assets/opencode-context/README.md`。

本仓的 `python3 scripts/test-all.py` 会跑插件的 JavaScript 单测，以及 term-gate、spec-lock、receipt-check、workspace-hygiene 的测试；机器上没有对应解释器（比如没装 `node`）的那组会跳过，并在结尾点名。

## 首次生成（initialize）

装完通用件还没有入口——入口是 `initialize` 给你的项目现场生成的三件套。它只问三个问题，答案决定生成质量：

| 问 | 答什么 | 答不出来 |
|---|---|---|
| 编译绿 ≠ 什么绿？（Gate 3 判什么） | 量化 = 回测 A/B；服务 = 压测；协议 = 互操作；前端 = E2E + 视觉回归 | 不生成——直接用 `neuron-looper-engineering` 就够 |
| 判决产物长什么样？ | 判据读哪些数字、按什么维度归因 | 只能落空槽，之后每轮都得补 |
| spec 放哪、有哪些兄弟 skill、哪个是 brainstorm？ | 定 Stage 0 装载路径与回写清单 | 缺 `<prefix>-brainstorm` 时会先生成它 |

生成结果 = `<前缀>-looper-milestone`（路由）+ `<前缀>-brainstorm`（讨论态否决庭）+ `<前缀>-testcase`（用例库）。判例区刻意留空，靠后面每轮的判决写回。

装完先按 `skills/neuron-looper-initialize/references/toolchain-probes.md` §3 的清单逐项检查这台机器（解释器、工作区、凭据文件、仓库、插件、临时目录）。`FAIL` 必须修好；`WARN`（常见于「还没有 .active-spec 指针」或「插件缺件」）要记下来。

检查之后把「这台机器」也记下来：把 `Machine`、`Harness hook`、`Context`（`opencode-context=...`）、`Toolchain` 这几行写进实例的 `repo-map.md`。换机器时按 `skills/neuron-looper-initialize/references/machine-migration.md` 的顺序重放。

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

`/goal`、`/automation` 这类斜杠命令是 OpenCode 自带的，不属于本 skill 家族。`/neuron-looper-xxx` 这种写法在 OpenCode 里不是 skill 调用。开分身不需要授权：任何工作只要有帮助都可以开分身；一批 ≥ 3 个相互独立的 issue 会自动触发 `neuron-looper-crew`。`manager` 只能由你触发。

### 日常操作（说这些话就行）

入口只有一个：`<前缀>-looper-milestone`。它自己判断本轮落哪一态。

| 你说 | 落到哪一态 | 会发生什么 |
|---|---|---|
| 「这个想法值不值得做」 | 讨论态 | PM 出方向图 → 六问否决庭 → 写 spec（目标 / 假设 / 证伪判据 / 可开工项）→ 交接面板 |
| 「【自动档】」 | 施工态 · 自驱 | 尽量少问；不问你就进入下一片之前，先打一个【剩余估算】块（还剩几片 · 编号与名称 · 大致工作量或时间 · 一行对齐） |
| 「开干」（spec 已施工中且可开工） | 施工态 | 切片 spec → pull 钉基线 → harness 奠基 → engineering（改码 + 独立评审）→ Gate 1 → Gate 2 testify/冒烟 → Gate 3 → SHIP |
| 「收一下 / 停在这 / 开新 session」 | 任意 | 收语料 + 重写状态头 + git 巡检 + 一屏交接卡；spec 留在在办 |
| 「收口」 | 里程碑收尾 | 措辞扫描到 0 → 写「▶ 结论记录」→ 置已收口 |
| 「归档」 | 已收口且全文无待答 | 移入 archive，之后只读 |
| 「开编队做 #1 #2」 | 执行风格，不是新车道 | 认领不重叠 → 并发起后台分身 → 主线程逐单复核 |
| 定时巡检 | 管理态（首行 `[manager-tick]`） | 只做分诊 / 派单 / 状态回写，不写产品代码、不调 harness |

施工态里每 30 次工具调用会收到一次自动的 `[checkpoint N]` 自检（目标是否漂 / 是否连撞 / 是否重复动作）——自动提示需要装可选的 `opencode-context` 插件，且只在显式调用过 milestone 的会话里出现，普通会话不会被打断。不装插件时，仍按文字规则做同样的自检。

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

skill 文件正文、触发词、引用裁决一律英文（对模型更稳，也便于外传）；中文只出现在写进 spec / 笔记 / README / 工单再被 grep 回来的**产物模板**里（如 `🏗 奠基记录` 行、spec 状态词）。

问句、选项、新写的 spec 和文档、以及回复，跟**你当前使用的语言**走。已经存在的项目文件保持原来的语言，不会为了迁就后一轮对话而去改写。固定标题（「术语与口径」/ `Terms & definitions`，「候选与不收」/ `Candidates & rejected`，以及基因表里其他标题）和你随手打的选项（`收` / `accept`，`改` / `edit`，`不收` / `reject`，`以后再问` / `later`，`【自动档】` / `[auto]`，`【手动档】` / `[manual]`）彼此等效。`term-gate.py` 两种写法都认。完整对照表在 `skills/neuron-looper-core/references/language.md`。

运行时对用户的输出默认仍跟 `AGENTS.md` 走；若本轮对话明显是另一种语言，就跟本轮走。

## 常见问题

**模型会自己加词条吗？** 不会。它可以建议名称、定义、父词和类别。只有你的回答才能写入、修改或退役一行。

**必须用 OpenCode 吗？** skill 文件任何 agent 都可以当文档读。真正的 skill 调用和可选的 `opencode-context` 插件（手动复制安装，不带安装脚本）是按 OpenCode 做的。其他 agent 不装它，记为 `opencode-context=skipped` 或 `not applicable`，按文字规则运行。

**这是绑死某一个产品的吗？** 不是。本仓是通用家族。项目路由和项目事实放在 `initialize` 在你仓库里生成的薄实例里。

**版本号看哪里？** 对外发布 tag 是 v1.2。内部骨架版本看 `neuron-looper-core` 标题里的 `(vNN)`（本版是 v80）；新 spec 带 `receipt-schema: v81`。实例用 `core_min` 记录它要求的最低版本，core 缺失或过旧即停。

**`/goal`、`/automation` 是这套 skill 吗？** 不是。它们是 OpenCode 自带的；可选的 `opencode-context` 插件不注册它们。skill 靠自然语言调用，或用 `@…` 点名。

**我的基因表已经是中文标题了，要改成英文吗？** 不用。中文别名仍然有效，不必只为了对齐英文规范名去改已经写好的标题。

## 参与贡献

欢迎拉取请求。请：

- 通用件保持**不绑定具体业务**：不写产品名、主机、IP 或聊天编号。
- 提交前跑 `python3 scripts/test-all.py`（插件 JavaScript 单测、term-gate、spec-lock、receipt-check、workspace-hygiene）。
- 共享规则放到 `neuron-looper-core`，并守住 `SKILL.md` 的体积预算。
- 同一说法已有中英两种形式时，两种都要认，不要再造第三种。
- 不要添加本仓实际上没有的 CI 徽章或用量数字。

## 许可证

按 [Apache License 2.0](LICENSE) 授权。
