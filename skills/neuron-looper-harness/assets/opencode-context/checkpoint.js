// checkpoint.js — construction-lane self-check, 骨架 v48.
//
// The agent never counts its own tool calls: this module counts bus events
// (`session.tool.called`, probed against the running agent — data.sessionID + location.directory)
// and hands one pending checkpoint to the next `context` hook, which is the only
// place we can put text in front of the model.
//
// Threshold: NEURON_LOOPER_CHECKPOINT_EVERY (default 30, <=0 disables).

import { createHash } from "node:crypto"

export const DEFAULT_CHECKPOINT_EVERY = 30
export const CHECKPOINT_QUESTIONS = [
  "目标是否还是本切片",
  "同一障碍是否已连撞 3 轮",
  "最近 5 次调用是否在重复同一动作",
]

// Scope gate (skeleton v53): the checkpoint belongs to the loop, so it fires only in a
// session that explicitly invoked a *-looper-milestone skill. `always` restores the old
// unconditional behaviour for a machine that wants it.
export function parseCheckpointScope(env = process.env) {
  const raw = String(env.NEURON_LOOPER_CHECKPOINT_SCOPE ?? "").trim().toLowerCase()
  return raw === "always" ? "always" : "milestone"
}

export const MILESTONE_PATTERN = /[a-z0-9][a-z0-9-]*-looper-milestone(?![a-z0-9-])/i
const RECOVERY_PATTERN = /(?:^|[^a-z0-9-])neuron-looper-(?:harness|engineering)(?![a-z0-9-])/i

export function looksLikeMilestone(text) {
  return MILESTONE_PATTERN.test(String(text ?? ""))
}

export function looksLikeRecoverySkill(text) {
  const value = String(text ?? "")
  let parsed = null
  try {
    parsed = JSON.parse(value)
  } catch {
    parsed = null
  }
  const id = parsed && typeof parsed === "object" && typeof parsed.id === "string" ? parsed.id : ""
  if (id) return looksLikeMilestone(id) || RECOVERY_PATTERN.test(id)
  return looksLikeMilestone(value) || RECOVERY_PATTERN.test(value)
}

export function createMilestoneTracker() {
  const active = new Set()
  return {
    mark(sessionID) {
      if (sessionID) active.add(sessionID)
    },
    has(sessionID) {
      return Boolean(sessionID) && active.has(sessionID)
    },
    drop(sessionID) {
      if (sessionID) active.delete(sessionID)
    },
    reset() {
      active.clear()
    },
  }
}

// A completed compaction can evict stage instructions even while the spec survives.
// Keep the notification session-scoped and consume it only when actually injected.
export function createCompactionRecovery() {
  const pending = new Set()
  const checkpoints = new Map()
  const nativeCheckpoints = new Map()
  const summaries = new Map()
  const digest = (value) => createHash("sha256").update(value.trim()).digest("hex")
  // The newest compaction is the one that matters: an older checkpoint may stay
  // in the message list after a second compaction.
  const nativeKey = (messages) => {
    if (!Array.isArray(messages)) return null
    for (let index = messages.length - 1; index >= 0; index -= 1) {
      const message = messages[index]
      if (message.role !== "assistant" || !Array.isArray(message.content)) continue
      for (let partIndex = message.content.length - 1; partIndex >= 0; partIndex -= 1) {
        const part = message.content[partIndex]
        if (part.type !== "compaction") continue
        const value = typeof part.id === "string" && part.id ? part.id : part.encrypted
        if (typeof value === "string" && value) return `native:${part.provider ?? ""}:${digest(value)}`
      }
    }
    return null
  }
  return {
    note(eventType, sessionID, active, text, providerMessages) {
      if (eventType !== "session.compaction.ended" || !sessionID || !active) return
      const key = nativeKey(providerMessages)
      if (key && nativeCheckpoints.get(sessionID) === key) return
      if (typeof text === "string" && text && summaries.get(sessionID) === digest(text)) return
      if (key) nativeCheckpoints.set(sessionID, key)
      if (typeof text === "string" && text) summaries.set(sessionID, digest(text))
      pending.add(sessionID)
    },
    observe(sessionID, messages, active) {
      if (!sessionID || !active || !Array.isArray(messages)) return
      const key = nativeKey(messages)
      if (key && nativeCheckpoints.get(sessionID) !== key) {
        nativeCheckpoints.set(sessionID, key)
        pending.add(sessionID)
      }
      let message = null
      for (let index = messages.length - 1; index >= 0; index -= 1) {
        const item = messages[index]
        if (item.role !== "user" || !Array.isArray(item.content)) continue
        if (item.content.some((part) => part.type === "text" && typeof part.text === "string" && part.text.startsWith("<conversation-checkpoint>"))) {
          message = item
          break
        }
      }
      if (!message?.id || checkpoints.get(sessionID) === `summary:${message.id}`) return
      const part = [...message.content].reverse().find((item) => item.type === "text" && item.text?.startsWith("<conversation-checkpoint>"))
      const summary = /<summary>\s*([\s\S]*?)\s*<\/summary>/.exec(part?.text ?? "")?.[1]
      checkpoints.set(sessionID, `summary:${message.id}`)
      if (summary) summaries.set(sessionID, digest(summary))
      pending.add(sessionID)
    },
    take(sessionID) {
      return pending.delete(sessionID)
    },
    drop(sessionID) {
      if (!sessionID) return
      pending.delete(sessionID)
      checkpoints.delete(sessionID)
      nativeCheckpoints.delete(sessionID)
      summaries.delete(sessionID)
    },
    reset() {
      pending.clear()
      checkpoints.clear()
      nativeCheckpoints.clear()
      summaries.clear()
    },
  }
}

export function compactionRecoveryText() {
  return "[上下文恢复] 压缩已完成：从当前 spec 核对目标、切片、决定、未验证项和下一步；进入当前阶段前重新读取所需 skill / reference。进场包缺失或截断时回读原文，不把未读当成不存在。切片出口清单（含截图行）与证据档要求不随压缩丢失：下一次切片出口前重读 status-report §3。"
}

// What to do with an armed checkpoint: none (nothing armed) / drop (wrong scope or state) /
// inject. Keeping the decision pure makes it testable without a live client.
export function checkpointDecision({ armed, active, scope, status, construction, every = DEFAULT_CHECKPOINT_EVERY }) {
  if (armed === null || armed === undefined) return "none"
  if (every <= 0) return "none"
  if (scope !== "always" && !active) return "drop"
  if (status !== null && status !== undefined && !construction.test(String(status))) return "drop"
  return "inject"
}

export function parseCheckpointEvery(env = process.env) {
  const raw = env.NEURON_LOOPER_CHECKPOINT_EVERY
  if (raw === undefined || String(raw).trim() === "") return DEFAULT_CHECKPOINT_EVERY
  const value = Number(raw)
  if (!Number.isFinite(value)) return DEFAULT_CHECKPOINT_EVERY
  if (value <= 0) return 0
  return Math.floor(value)
}

export function checkpointText(n, every = DEFAULT_CHECKPOINT_EVERY) {
  return [
    `[checkpoint ${n}] 施工态自检（每 ${every} 次工具调用一次，骨架 v48）：`,
    `- ${CHECKPOINT_QUESTIONS.join("？")}？`,
    "- 回复开头先答这一句；结论只能是 继续 / 换路 / 停下问用户。走歪就停，不许静默跳过。",
  ].join("\n")
}

export function createCheckpoint({ every = DEFAULT_CHECKPOINT_EVERY } = {}) {
  const counts = new Map()
  const pending = new Map()

  return {
    get every() {
      return every
    },
    // Called once per tool call; the Nth call arms one checkpoint.
    noteToolCall(sessionID) {
      if (!sessionID || every <= 0) return
      const next = (counts.get(sessionID) ?? 0) + 1
      counts.set(sessionID, next)
      if (next % every === 0) pending.set(sessionID, next)
    },
    peek(sessionID) {
      return pending.get(sessionID) ?? null
    },
    // Consume only when the caller actually injects it.
    take(sessionID) {
      const n = pending.get(sessionID)
      if (n === undefined) return null
      pending.delete(sessionID)
      return n
    },
    count(sessionID) {
      return counts.get(sessionID) ?? 0
    },
    reset(sessionID) {
      if (sessionID === undefined) {
        counts.clear()
        pending.clear()
        return
      }
      counts.delete(sessionID)
      pending.delete(sessionID)
    },
  }
}
