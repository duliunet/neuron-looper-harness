import React from "react";
import { AbsoluteFill } from "remotion";

const FONT =
  '"Noto Sans CJK SC", "Noto Sans CJK TC", "Noto Sans CJK JP", "Noto Sans", sans-serif';

const C = {
  bg: "#f7f8fa",
  ink: "#1f2430",
  muted: "#6b7280",
  line: "#c9ced8",
  blue: "#2563eb",
  purple: "#7c3aed",
  teal: "#0f766e",
  amber: "#b45309",
  rose: "#be123c",
  slate: "#334155",
};

const S = {
  page: {
    backgroundColor: C.bg,
    color: C.ink,
    fontFamily: FONT,
    padding: "56px 64px",
    boxSizing: "border-box" as const,
  },
  kicker: { fontSize: 18, letterSpacing: 3, color: C.muted, fontWeight: 600 },
  title: { fontSize: 42, fontWeight: 800, marginTop: 10, letterSpacing: -0.5 },
  subtitle: { fontSize: 18, color: C.muted, marginTop: 8 },
};

const Box: React.FC<{
  title: string;
  body?: string;
  accent?: string;
  width?: number | string;
  height?: number;
  dashed?: boolean;
  small?: boolean;
}> = ({ title, body, accent = C.blue, width, height, dashed, small }) => (
  <div
    style={{
      width,
      height,
      boxSizing: "border-box",
      border: `2px ${dashed ? "dashed" : "solid"} ${accent}`,
      borderRadius: 12,
      background: "#ffffff",
      padding: small ? "10px 12px" : "12px 16px",
      display: "flex",
      flexDirection: "column",
      justifyContent: "center",
      gap: 4,
      boxShadow: "0 1px 2px rgba(15,23,42,0.06)",
    }}
  >
    <div
      style={{
        fontSize: small ? 16 : 19,
        fontWeight: 700,
        color: accent,
        lineHeight: 1.25,
      }}
    >
      {title}
    </div>
    {body ? (
      <div style={{ fontSize: small ? 12.5 : 14, color: C.muted, lineHeight: 1.45 }}>
        {body}
      </div>
    ) : null}
  </div>
);

const Outline: React.FC<{
  label: string;
  color?: string;
  width?: number | string;
  children: React.ReactNode;
}> = ({ label, color = C.slate, width, children }) => (
  <div
    style={{
      width,
      border: `2px solid ${color}`,
      borderRadius: 18,
      padding: "14px 16px 16px",
      background: "rgba(255,255,255,0.55)",
      boxSizing: "border-box",
    }}
  >
    <div
      style={{
        fontSize: 15,
        fontWeight: 700,
        letterSpacing: 2,
        color,
        marginBottom: 12,
      }}
    >
      {label}
    </div>
    {children}
  </div>
);

const ArrowRight: React.FC<{ color?: string; width?: number }> = ({
  color = C.line,
  width = 40,
}) => (
  <div
    style={{
      width,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      color,
      fontSize: 26,
      fontWeight: 700,
      flexShrink: 0,
    }}
  >
    →
  </div>
);

const ArrowDown: React.FC<{ color?: string; height?: number }> = ({
  color = C.line,
  height = 34,
}) => (
  <div
    style={{
      height,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      color,
      fontSize: 24,
      fontWeight: 700,
    }}
  >
    ↓
  </div>
);

const Legend: React.FC = () => (
  <div style={{ display: "flex", gap: 26, fontSize: 14, color: C.muted, marginTop: 14 }}>
    <span>
      <b style={{ color: C.blue }}>实线</b> = ★显式调入★（真实 Skill 调用，留回执）
    </span>
    <span>
      <b style={{ color: C.purple }}>虚线</b> = 按需 / 仅用户开口后
    </span>
    <span>
      <b style={{ color: C.amber }}>橙色</b> = 闸 / 判决点
    </span>
  </div>
);

/** Diagram A — who calls whom. */
export const LooperFlowA: React.FC = () => {
  return (
    <AbsoluteFill style={S.page}>
      <div style={S.kicker}>图 A · 家族关系</div>
      <div style={S.title}>谁调用谁</div>
      <div style={S.subtitle}>
        OpenCode skill 家族：入口一句话 → 编排 → 阶段件 → 回写；每一跳都是真实的 Skill 调用
      </div>

      <div style={{ display: "flex", gap: 12, marginTop: 34 }}>
        <Box small title="用户一句话" body="需求 / 继续 / 收尾" width={210} accent={C.slate} />
        <Box small title="GitLab issue" body="任务源（可选）" width={210} accent={C.slate} />
        <Box small title="定时 tick" body="[manager-tick] 只分诊" width={210} accent={C.slate} />
        <div style={{ alignSelf: "center", fontSize: 24, color: C.line }}>→</div>
        <div style={{ flex: 1 }} />
        <Box
          small
          dashed
          title="crew · 编队派工"
          body="用户本轮开口才进；不减任何闸"
          width={280}
          accent={C.purple}
        />
        <Box
          small
          dashed
          title="manager · 定时与派单"
          body="只 triage / 回写 / 待你点名"
          width={280}
          accent={C.purple}
        />
      </div>

      <ArrowDown />

      <Outline label="编排层" color={C.blue}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <Box
            title="<prefix>-looper-milestone"
            body="项目实例：三车道 · 阶段链 · 四道闸 · 回写"
            width={430}
            accent={C.blue}
          />
          <ArrowRight color={C.blue} width={56} />
          <Box
            title="neuron-looper-harness"
            body="目标卡 → 接地 → 开庭裁决 → 按类型分流 → 验收 → 结论记录"
            width={520}
            accent={C.blue}
          />
          <div style={{ flex: 1 }} />
          <Box
            small
            dashed
            title="<prefix>-brainstorm"
            body="讨论态 · 六问 · 否决票"
            width={230}
            accent={C.purple}
          />
        </div>
      </Outline>

      <ArrowDown />

      <Outline label="阶段件（按阶段显式调入）" color={C.teal}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <Box small title="bg-memory" body="接地 · 模块全景" width={186} accent={C.teal} />
          <ArrowRight />
          <Box small dashed title="debate" body="验证庭（可选）" width={176} accent={C.purple} />
          <ArrowRight />
          <Box small title="engineering" body="实现 → 主线程评审" width={196} accent={C.teal} />
          <ArrowRight />
          <Box small title="testify" body="定档 + 计划卡" width={176} accent={C.amber} />
          <ArrowRight />
          <Box small title="冒烟底座" body="<prefix>-frame-test" width={186} accent={C.amber} />
          <ArrowRight />
          <Box small title="<prefix>-testcase" body="可重复路径 → 用例" width={200} accent={C.teal} />
        </div>
      </Outline>

      <ArrowDown />

      <Outline label="控制面与出口" color={C.slate}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <Box small title="pm" body="模糊想法 · 2–3 方向" width={200} accent={C.purple} />
          <Box
            small
            title="initialize"
            body="生成三实例：milestone / brainstorm / testcase"
            width={370}
            accent={C.purple}
          />
          <Box small title="gitlab" body="取单 · 回写 · 从不合主线" width={250} accent={C.slate} />
          <Box small title="readme" body="收尾对账" width={150} accent={C.slate} />
          <Box small title="回写" body="case-law · spec · 用例库" width={230} accent={C.slate} />
        </div>
      </Outline>

      <Legend />
    </AbsoluteFill>
  );
};

const Chip: React.FC<{ text: string; color?: string }> = ({ text, color = C.amber }) => (
  <div
    style={{
      padding: "6px 10px",
      borderRadius: 999,
      border: `2px solid ${color}`,
      color,
      fontSize: 13,
      fontWeight: 700,
      background: "#fff",
      whiteSpace: "nowrap",
    }}
  >
    {text}
  </div>
);

const Stage: React.FC<{ n: string; title: string; body: string; color?: string }> = ({
  n,
  title,
  body,
  color = C.slate,
}) => (
  <div
    style={{
      border: `2px solid ${color}`,
      borderRadius: 12,
      background: "#fff",
      padding: "10px 12px",
      width: 178,
      boxSizing: "border-box",
    }}
  >
    <div style={{ fontSize: 12, color: C.muted, fontWeight: 700, letterSpacing: 1 }}>{n}</div>
    <div style={{ fontSize: 16, fontWeight: 800, color, marginTop: 2 }}>{title}</div>
    <div style={{ fontSize: 12.5, color: C.muted, marginTop: 3, lineHeight: 1.35 }}>{body}</div>
  </div>
);

/** Diagram B — one round lifecycle. */
export const LooperFlowB: React.FC = () => {
  return (
    <AbsoluteFill style={S.page}>
      <div style={S.kicker}>图 B · 一轮生命周期</div>
      <div style={S.title}>从一句话到可回忆的结论</div>
      <div style={S.subtitle}>
        三车道（管理 / 讨论 / 施工）不新增第四态；每片一个 commit，判决与用例同轮回写
      </div>

      <div style={{ marginTop: 26 }}>
        <Outline label="讨论态 · 只写 spec，不写代码" color={C.purple}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <Stage n="PM" title="想法成形" body="需求确认单 + 2–3 方向" color={C.purple} />
            <ArrowRight />
            <Stage n="GATE 0" title="六问 / 否决庭" body="判需求立不立得住" color={C.purple} />
            <ArrowRight />
            <Stage n="SPEC" title="目标三层 + 开发计划" body="每模块一行 ☐/◐/☑" color={C.purple} />
            <ArrowRight />
            <Chip text="开干面板（用户点头）" />
            <div style={{ flex: 1 }} />
            <div style={{ fontSize: 13, color: C.muted, maxWidth: 230, lineHeight: 1.5 }}>
              管理态：定时 tick 只 triage / 回写 / 列「待你点名」，不写代码、不开 subagent
            </div>
          </div>
        </Outline>
      </div>

      <div style={{ display: "flex", justifyContent: "center", color: C.line, fontSize: 24 }}>↓</div>

      <Outline label="施工态 · 每片过闸再开下一片" color={C.blue}>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <Stage n="STAGE 1" title="切片 spec" body="≤1 模块 / ≤5 文件 / 1 套冒烟" color={C.blue} />
          <ArrowRight width={26} />
          <Stage n="STAGE 2" title="钉基线" body="先 git pull，再取坐标" color={C.blue} />
          <ArrowRight width={26} />
          <Stage n="STAGE 3" title="harness → engineering" body="有奠基记录才可跳过" color={C.blue} />
          <ArrowRight width={26} />
          <Stage n="汇报" title="台账 + 回执" body="receipt harness✓ engineering✓" color={C.blue} />
          <ArrowRight width={26} />
          <Chip text="GATE 1 编译 + 全量单测" />
          <div style={{ fontSize: 12, color: C.muted, marginLeft: 4, whiteSpace: "nowrap" }}>
            ↓ 接下一行
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "center", color: C.line, fontSize: 22, margin: "8px 0" }}>
          ↓
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <Stage n="GATE 2" title="testify 定档" body="档位 + 计划卡（主线程写）" color={C.amber} />
          <ArrowRight width={26} />
          <Stage n="冒烟" title="真链底座" body="下一步就是这次 Skill 调用" color={C.amber} />
          <ArrowRight width={26} />
          <Stage n="用例" title="<prefix>-testcase" body="会重复的路径同轮落用例" color={C.amber} />
          <ArrowRight width={26} />
          <Stage n="GATE 3" title="域终审" body="按档位；长跑先签字" color={C.amber} />
          <ArrowRight width={26} />
          <Stage n="SHIP" title="提交 + 推送" body="墓碑清扫 · changelog · 聚合评审" color={C.blue} />
        </div>
      </Outline>

      <div style={{ display: "flex", justifyContent: "center", color: C.line, fontSize: 24 }}>↓</div>

      <Outline label="收口 · 结论要能被下一轮回忆" color={C.teal}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Stage n="STAGE 6" title="回写" body="spec 每片；判决入 case-law" color={C.teal} />
          <ArrowRight />
          <Stage n="STAGE 7" title="全景对比图" body="里程碑收口时一张" color={C.teal} />
          <ArrowRight />
          <Stage n="STAGE 8" title="README 对账" body="仅 readme: yes" color={C.teal} />
          <ArrowRight />
          <Chip text="结论记录 + 交接面板" color={C.teal} />
          <div style={{ flex: 1 }} />
          <div style={{ fontSize: 13, color: C.muted, maxWidth: 300, lineHeight: 1.5 }}>
            「收一下」≠ 收口 ≠ 归档：收一下只整理与交接，spec 留在在办
          </div>
        </div>
      </Outline>

      <div style={{ display: "flex", gap: 22, marginTop: 18, fontSize: 14, color: C.muted }}>
        <span>
          <b style={{ color: C.purple }}>讨论</b> 只写 spec
        </span>
        <span>
          <b style={{ color: C.blue }}>施工</b> 每片 Gate 1 + Gate 2 + 单独 commit
        </span>
        <span>
          <b style={{ color: C.amber }}>闸</b> 回执按切片计，本会话调过不算豁免
        </span>
        <span>
          <b style={{ color: C.teal }}>回写</b> 判决 / 用例 / README 各有落点
        </span>
      </div>
    </AbsoluteFill>
  );
};
