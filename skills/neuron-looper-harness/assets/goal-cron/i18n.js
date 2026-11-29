// i18n.js — user-facing strings and date formats keyed by `user_language`.
// Source: the looper-project block in <workspace>/.vscode/skills/<prefix>-looper-milestone/references/project.md.
// The plugin cannot see the language of the user's latest message when a command or timer
// fires, so a missing / unreadable / invalid value keeps the legacy default (zh-CN): an existing
// Chinese install never silently turns English. A valid tag that is not in the table → en.
// Never throws, never warns. Model-facing prompts (goal / checkpoint / entry pack) are unchanged.
import { readFileSync, readdirSync } from "node:fs"
import { join } from "node:path"
import { findDocsDir } from "./entry-pack.js"

export const DEFAULT_LANGUAGE = "zh-CN"
const TAG = /^[A-Za-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$/

export const STRINGS = {
  "zh-CN": {
    weekdays: ["周日", "周一", "周二", "周三", "周四", "周五", "周六"],
    today: "今天", tomorrow: "明天",
    date: (d, w) => `${d.getMonth() + 1}月${d.getDate()}日 ${w}`,
    usageLoopStop: "用法: /loop stop <job-id>",
    usageLoopCreate: "用法: /loop <cron|Nm> <任务>",
    usageLoop: "用法: /loop <cron|Nm> <任务> | /loop list | /loop stop <job-id>",
    usageGoal: "/goal <目标> | status | pause | resume | stop | replace <新目标>",
    replaceNeedsGoal: "replace 后需要提供新目标",
    maxRounds: "maxRounds 必须是 1–100 的整数",
    cronMinuteOnly: "当前兼容层只支持分钟级 cron，例如 */10 * * * * 或 7,37 * * * *",
    cronInterval: "cron 分钟间隔必须是 1–59",
    cronMinuteInvalid: "cron 分钟字段无效",
    noGoal: "当前会话没有 goal。",
    noLoop: "当前没有 loop。",
    progress: "进度", goalLabel: "目标", created: "创建", pauseReason: "暂停原因", next: "下一次",
    goalStarted: (n, g) => `goal 已启动（第 1/${n} 轮）：${g}`,
    goalResumed: (g) => `goal 已恢复：${g}`,
    goalStopped: "goal 已停止。",
    goalMaxRounds: (n) => `goal 已暂停：达到最大轮数 ${n}。使用 /goal status 查看，/goal resume 继续。`,
    goalAutoFail: (e) => `goal 已暂停：自动续投失败：${e}`,
    goalFailed: (e) => `goal 操作失败：${e}`,
    loopCreated: (id, cron, at) => `loop 已创建：${id} · ${cron} · 下一次 ${at}`,
    loopDeleted: (id) => `已删除 job ${id}`,
    loopNotFound: (id) => `未找到 job ${id}`,
    loopFailed: (e) => `loop 操作失败：${e}`,
    goalExists: "当前会话已有 goal；使用 /goal replace <新目标> 或先 /goal stop",
    goalEmpty: "目标不能为空",
  },
  en: {
    weekdays: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
    today: "today", tomorrow: "tomorrow",
    date: (d, w) => `${w} ${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.getMonth()]} ${d.getDate()}`,
    usageLoopStop: "Usage: /loop stop <job-id>",
    usageLoopCreate: "Usage: /loop <cron|Nm> <task>",
    usageLoop: "Usage: /loop <cron|Nm> <task> | /loop list | /loop stop <job-id>",
    usageGoal: "/goal <goal> | status | pause | resume | stop | replace <new goal>",
    replaceNeedsGoal: "replace needs a new goal",
    maxRounds: "maxRounds must be an integer from 1 to 100",
    cronMinuteOnly: "Only minute-level cron is supported, e.g. */10 * * * * or 7,37 * * * *",
    cronInterval: "cron minute interval must be 1–59",
    cronMinuteInvalid: "invalid cron minute field",
    noGoal: "This session has no goal.",
    noLoop: "No loops.",
    progress: "Progress", goalLabel: "Goal", created: "Created", pauseReason: "Paused because", next: "next",
    goalStarted: (n, g) => `goal started (round 1/${n}): ${g}`,
    goalResumed: (g) => `goal resumed: ${g}`,
    goalStopped: "goal stopped.",
    goalMaxRounds: (n) => `goal paused: reached the round limit ${n}. /goal status to inspect, /goal resume to continue.`,
    goalAutoFail: (e) => `goal paused: auto-continue failed: ${e}`,
    goalFailed: (e) => `goal command failed: ${e}`,
    loopCreated: (id, cron, at) => `loop created: ${id} · ${cron} · next ${at}`,
    loopDeleted: (id) => `deleted job ${id}`,
    loopNotFound: (id) => `job ${id} not found`,
    loopFailed: (e) => `loop command failed: ${e}`,
    goalExists: "This session already has a goal; use /goal replace <new goal> or /goal stop first",
    goalEmpty: "goal must not be empty",
  },
}

// Any value → a key of STRINGS. Missing / non-string / malformed → DEFAULT_LANGUAGE.
export function normalizeLanguage(value) {
  if (typeof value !== "string" || !TAG.test(value.trim())) return DEFAULT_LANGUAGE
  const tag = value.trim().toLowerCase()
  if (tag === "zh" || tag.startsWith("zh-") || tag.startsWith("zh_")) return "zh-CN"
  return "en"
}

export const strings = (lang) => STRINGS[normalizeLanguage(lang)] ?? STRINGS[DEFAULT_LANGUAGE]

const pad = (n) => String(n).padStart(2, "0")
const dayIndex = (d) => Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000)

// Local time: "今天 17:28" / "today 17:28", "明天 …" / "tomorrow …", else "10月31日 周六 17:28" / "Sat Oct 31 17:28".
export function formatTime(ms, lang, now = Date.now()) {
  const s = strings(lang)
  const d = new Date(ms)
  const diff = dayIndex(d) - dayIndex(new Date(now))
  const clock = `${pad(d.getHours())}:${pad(d.getMinutes())}`
  const day = diff === 0 ? s.today : diff === 1 ? s.tomorrow : s.date(d, s.weekdays[d.getDay()])
  return `${day} ${clock}`
}

// Raw `user_language` from one project.md, or undefined.
export function readProjectLanguage(file) {
  try {
    const text = readFileSync(file, "utf8")
    const block = /^```json[ \t]+looper-project[^\n]*\n([\s\S]*?)^```/m.exec(text)
    if (!block) return undefined
    const value = JSON.parse(block[1])?.user_language
    return typeof value === "string" ? value : undefined
  } catch {
    return undefined
  }
}

// Workspace language: the given prefix's milestone wins; without a prefix, use the value only
// when every milestone that sets one agrees. Anything else → DEFAULT_LANGUAGE.
export function resolveLanguage(directory, prefix = "") {
  try {
    const docs = directory ? findDocsDir(directory) : null
    if (!docs) return DEFAULT_LANGUAGE
    const skills = join(docs, "..", "skills")
    const file = (name) => join(skills, name, "references", "project.md")
    if (prefix) {
      const own = readProjectLanguage(file(`${prefix}-looper-milestone`))
      if (own !== undefined) return normalizeLanguage(own)
    }
    const values = new Set()
    for (const name of readdirSync(skills)) {
      if (!name.endsWith("-looper-milestone")) continue
      const value = readProjectLanguage(file(name))
      if (value !== undefined) values.add(normalizeLanguage(value))
    }
    return values.size === 1 ? [...values][0] : DEFAULT_LANGUAGE
  } catch {
    return DEFAULT_LANGUAGE
  }
}
