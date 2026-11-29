# Architecture note template (docs/architecture/<module>.md)

> **Read when**: writing or updating a `docs/architecture/<module>.md` note.


This template holds **only what the code cannot tell you**. Function lists, data
flow diagrams, and type definitions do not belong here — `neuron-looper-bg-memory`
scans those live from the code during recall, and writing them into the note only
makes it go stale immediately and become a source of drift.

The note's sole job: preserve the "why", and the judgment behind "how far it
got", so that future-you (or a teammate) never has to re-derive the design intent
from scratch.

The template headings below are machine keys and stay verbatim (`neuron-looper-core/references/language.md`
§ Machine keys); the note content follows the user's current language.

---

```markdown
# <模块名> 架构笔记

> 维护约定: 只记代码读不出的东西 (为什么/坑/约束/未决)。代码骨架由 neuron-looper-bg-memory 回忆时现场扫。
> 最近核对现状: <YYYY-MM-DD>

## 一句话定位
<这个模块在整个系统里干什么, 跟谁交互; 种类: 后端 / 前端 / 全栈>

## 归属边界 (两栈; 这是 looper 各层共用的模块边界权威)
- 后端: <目录或文件清单, 如 internal/server.go>; 纯前端模块写"无"
- 前端: <pages/... components/... api/... 清单; 纯后端模块写"无">
- 不属于本模块但常被误归的: <文件> → 实际归 <模块>
(为什么写在笔记里: 哪些文件算一个模块是设计决定, 代码读不出来; 冒烟路由 <prefix>-frame-test-<module> 与 distill <prefix>-frame-<module> 都按这里判归属)

## 跨栈契约表 (全栈模块才有)
| RPC | 后端 struct 字段 (json tag) | 前端读取字段 | 备注 |
|---|---|---|---|
(每个页面读取的字段一行; 字段大小写以 struct 有无 json tag 为准, 前端照真实名抄不凭直觉)

## 关键设计决策 (为什么这么做)
- **<决策点>**: 选了 <方案A>, 否决了 <方案B>。原因: <为什么>。
  (示例: 上报方向选汇总端拉取而非采集端推送, 因为推送要求采集端知道汇总端是谁, 跨进程拓扑下做不到)

## 关键约束 / 前提
- <硬约束>: <说明>。
  (示例: 每个数据键唯一归属一个采集节点, 汇总端按最新者路由, 无双活)

## 踩过的坑
- <现象> → 根因 <...> → 现在的处理 <...>。
  (示例: 样本太稀疏, 某个闸因计数恒=1 被迫关掉)

## 未决项 / 待定夺
- <还没想清楚的开放问题>, 待 <什么条件> 再决策。
  (示例: group 成员按 Symbol/Source/Kind 哪个维度划分, 待实盘经验定夺)

## 与 spec 的对应
- 相关 spec: <.vscode/docs/<prefix>/spec-<日期>-<主题>.md>
- (进度细节不抄在这里, 看该 spec 的【当前可开工项】与 🏗 奠基记录; 此处只记笔记与哪份 spec 挂钩)
```

---

## Why the split works this way

Code changes and progress changes, but **design intent and the traps you hit
rarely change**. Hand the volatile parts (skeleton, progress) to live scanning
and the in-flight spec, hand the stable parts (why, constraints, traps) to the note. Each
does the job it's good at, and drift is squeezed to a minimum.

If you catch yourself about to write "function X calls function Y" into the note,
stop — that's the code's job, not the note's. The two exceptions that *do* belong
here are the ownership boundary (which files form this module — a design decision)
and the cross-stack contract table (the one place both stacks' field names meet).
