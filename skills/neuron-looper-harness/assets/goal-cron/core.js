import { randomBytes } from "node:crypto"
import { readFileSync } from "node:fs"
import { formatTime, strings } from "./i18n.js"

export const DEFAULT_GOAL_ROUNDS = 20
export const JOB_TTL_MS = 7 * 24 * 60 * 60 * 1000
export const SERVER_KEY = "runtime/server"

export function serverIdentity(pid = process.pid) {
  try {
    const stat = readFileSync(`/proc/${pid}/stat`, "utf8")
    const startTicks = stat.slice(stat.lastIndexOf(")") + 2).split(" ")[19]
    return `${pid}:${startTicks}`
  } catch {
    return `${pid}:uptime-${Math.round(process.uptime())}`
  }
}

export function parseLoopCommand(text, lang) {
  const s = strings(lang)
  const value = text.trim()
  if (!value) return { action: "help" }
  const parts = value.split(/\s+/)
  const head = parts[0].toLowerCase()
  if (head === "list") return { action: "list" }
  if (head === "stop") {
    return parts[1] ? { action: "stop", id: parts[1] } : { action: "error", message: s.usageLoopStop }
  }
  const every = parts[0].match(/^(\d{1,2})m$/)
  if (every) {
    const prompt = parts.slice(1).join(" ").trim()
    if (!prompt) return { action: "error", message: s.usageLoopCreate }
    return { action: "create", cron: `*/${Number(every[1])} * * * *`, prompt }
  }
  if (parts.length >= 6) {
    const cron = parts.slice(0, 5).join(" ")
    const prompt = parts.slice(5).join(" ").trim()
    if (prompt) {
      try {
        parseCron(cron, lang)
      } catch (error) {
        return { action: "error", message: error.message }
      }
      return { action: "create", cron, prompt }
    }
  }
  return { action: "error", message: s.usageLoop }
}

export function shouldFire(job, now = Date.now(), toleranceMs = 1000) {
  return job.nextAt <= now + toleranceMs
}

export function createMutex(scope = globalThis) {
  const chains = (scope[Symbol.for("neuron.looper.mutex")] ??= new Map())
  return (id, task) => {
    const previous = chains.get(id) ?? Promise.resolve()
    const run = previous.then(() => task())
    const tail = run.then(() => {}, () => {})
    chains.set(id, tail)
    tail.then(() => {
      if (chains.get(id) === tail) chains.delete(id)
    })
    return run
  }
}

export function createContinuationGuard(scope = globalThis) {
  const state = (scope[Symbol.for("neuron.looper.continuing")] ??= new Set())
  return {
    tryEnter(sessionID) {
      if (state.has(sessionID)) return false
      state.add(sessionID)
      return true
    },
    leave(sessionID) {
      state.delete(sessionID)
    },
  }
}

export function parseGoalCommand(text, lang) {
  const value = text.trim()
  if (!value) return { action: "help" }
  const [head, ...tail] = value.split(/\s+/)
  const action = head.toLowerCase()
  if (["status", "pause", "resume", "stop"].includes(action)) return { action }
  if (action === "replace") {
    const goal = tail.join(" ").trim()
    return goal ? { action, goal } : { action: "error", message: strings(lang).replaceNeedsGoal }
  }
  return { action: "start", goal: value }
}

export function normalizeMaxRounds(value, lang) {
  if (value === undefined || value === null) return DEFAULT_GOAL_ROUNDS
  const rounds = Number(value)
  if (!Number.isInteger(rounds) || rounds < 1 || rounds > 100) {
    throw new Error(strings(lang).maxRounds)
  }
  return rounds
}

export function parseCron(cron, lang) {
  const s = strings(lang)
  const fields = cron.trim().split(/\s+/)
  if (fields.length !== 5 || fields.slice(1).some((field) => field !== "*")) {
    throw new Error(s.cronMinuteOnly)
  }
  const minute = fields[0]
  const every = minute.match(/^\*\/(\d{1,2})$/)
  if (every) {
    const interval = Number(every[1])
    if (interval < 1 || interval > 59) throw new Error(s.cronInterval)
    return { type: "every", interval }
  }
  const minutes = [...new Set(minute.split(",").map(Number))].sort((a, b) => a - b)
  if (!minutes.length || minutes.some((value) => !Number.isInteger(value) || value < 0 || value > 59)) {
    throw new Error(s.cronMinuteInvalid)
  }
  return { type: "minutes", minutes }
}

export function nextCronTime(cron, afterMs) {
  const parsed = parseCron(cron)
  const cursor = new Date(afterMs)
  cursor.setSeconds(0, 0)
  cursor.setMinutes(cursor.getMinutes() + 1)
  for (let checked = 0; checked < 24 * 60; checked += 1) {
    const minute = cursor.getMinutes()
    const match = parsed.type === "every" ? minute % parsed.interval === 0 : parsed.minutes.includes(minute)
    if (match) return cursor.getTime()
    cursor.setMinutes(cursor.getMinutes() + 1)
  }
  throw new Error("无法计算下一次 cron 时间")
}

export function createJobID() {
  return randomBytes(4).toString("hex")
}

export function goalPrompt(goal, round, maxRounds) {
  return [
    `[goal-loop ${round}/${maxRounds}]`,
    goal,
    "继续推进这个目标。先检查上一轮结果和当前仓库状态，不要重复已完成的工作。",
    "每片收尾：冒烟+部署绿后立即填切片出口清单（testify/smoke/deploy/review/plan/⑤ 已完成 x/y≈p%（剩 n 项）· 下一步）；gate.sh slice 可选。",
    "只有目标及其验证条件均已完成后，调用 goal_complete；需要用户决策、权限或存在设计冲突时，调用 goal_pause。",
  ].join("\n")
}

export function goalSystemReminder(goal, round, maxRounds) {
  return [
    `当前会话有持续目标（第 ${round}/${maxRounds} 轮）：${goal}`,
    "不要仅声称完成。完成后必须调用 goal_complete，并提供摘要与验证证据。",
    "每片收尾：冒烟+部署绿后立即填切片出口清单（testify/smoke/deploy/review/plan/⑤ 已完成 x/y≈p%（剩 n 项）· 下一步）；gate.sh slice 可选。",
    "若需要用户决策、权限或遇到设计冲突，调用 goal_pause，说明原因并停止自动续跑。",
  ].join("\n")
}

export function formatGoal(goal, lang, now = Date.now()) {
  const s = strings(lang)
  if (!goal) return s.noGoal
  return [
    `goal: ${goal.status}`,
    `${s.progress}: ${goal.round}/${goal.maxRounds}`,
    `${s.goalLabel}: ${goal.goal}`,
    `${s.created}: ${formatTime(goal.createdAt, lang, now)}`,
    goal.reason ? `${s.pauseReason}: ${goal.reason}` : undefined,
  ].filter(Boolean).join("\n")
}

export function formatJobs(jobs, lang, now = Date.now()) {
  if (!jobs.length) return strings(lang).noLoop
  return jobs.map((job) => [
    `${job.id} · ${job.active ? "active" : "stopped"} · ${job.cron}`,
    `${strings(lang).next} ${formatTime(job.nextAt, lang, now)}`,
    job.prompt.split("\n", 1)[0],
  ].join(" · ")).join("\n")
}
