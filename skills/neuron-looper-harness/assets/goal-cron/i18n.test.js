import test from "node:test"
import assert from "node:assert/strict"
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { formatGoal, formatJobs, parseLoopCommand } from "./core.js"
import { DEFAULT_LANGUAGE, formatTime, normalizeLanguage, resolveLanguage } from "./i18n.js"

// Fixed local times so weekday / today / tomorrow are deterministic in any timezone.
const NOW = new Date(2026, 9, 30, 9, 0).getTime() // Fri Oct 30 2026 09:00 local
const LATER = new Date(2026, 9, 30, 17, 28).getTime()
const TOMORROW = new Date(2026, 9, 31, 8, 5).getTime()
const NEXT_WEEK = new Date(2026, 10, 3, 7, 0).getTime() // Tue Nov 3

function workspace(blocks) {
  const root = mkdtempSync(join(tmpdir(), "goal-cron-i18n-"))
  mkdirSync(join(root, ".vscode", "docs"), { recursive: true })
  for (const [prefix, body] of Object.entries(blocks)) {
    const refs = join(root, ".vscode", "skills", `${prefix}-looper-milestone`, "references")
    mkdirSync(refs, { recursive: true })
    if (body !== null) writeFileSync(join(refs, "project.md"), `# cfg\n\n\`\`\`json looper-project\n${body}\n\`\`\`\n`)
  }
  return root
}

test("normalizeLanguage: zh* → zh-CN, other valid tag → en, missing / invalid → default zh-CN", () => {
  assert.equal(DEFAULT_LANGUAGE, "zh-CN")
  for (const v of ["zh-CN", "zh", "zh-TW", "zh_Hans"]) assert.equal(normalizeLanguage(v), "zh-CN")
  for (const v of ["en", "en-US", "fr", "ja-JP"]) assert.equal(normalizeLanguage(v), "en")
  for (const v of [undefined, null, 3, "", "  ", "bogus tag!", "x"]) assert.equal(normalizeLanguage(v), "zh-CN")
})

test("zh-CN date table: today / tomorrow / weekday, month-day order", () => {
  assert.equal(formatTime(LATER, "zh-CN", NOW), "今天 17:28")
  assert.equal(formatTime(TOMORROW, "zh-CN", NOW), "明天 08:05")
  assert.equal(formatTime(NEXT_WEEK, "zh-CN", NOW), "11月3日 周二 07:00")
})

test("en date table: today / tomorrow / weekday, weekday-month-day order", () => {
  assert.equal(formatTime(LATER, "en", NOW), "today 17:28")
  assert.equal(formatTime(TOMORROW, "en", NOW), "tomorrow 08:05")
  assert.equal(formatTime(NEXT_WEEK, "en", NOW), "Tue Nov 3 07:00")
})

test("core strings follow the language; omitted language keeps legacy Chinese", () => {
  assert.equal(formatGoal(null), "当前会话没有 goal。")
  assert.equal(formatGoal(null, "en"), "This session has no goal.")
  assert.equal(formatJobs([], "en"), "No loops.")
  assert.match(parseLoopCommand("10m", "en").message, /^Usage/)
  assert.match(parseLoopCommand("10m").message, /用法/)
  assert.match(parseLoopCommand("0 3 * * * x", "en").message, /minute-level/)
  const goal = { status: "active", round: 2, maxRounds: 5, goal: "g", createdAt: LATER }
  assert.match(formatGoal(goal, "en", NOW), /Progress: 2\/5[\s\S]*Created: today 17:28/)
  assert.match(formatGoal(goal, "zh-CN", NOW), /进度: 2\/5[\s\S]*创建: 今天 17:28/)
})

test("resolveLanguage reads user_language; missing / invalid / no config never throws and stays zh-CN", () => {
  assert.equal(resolveLanguage(workspace({ demo: '{"user_language":"en"}' })), "en")
  assert.equal(resolveLanguage(workspace({ demo: '{"user_language":"zh-CN"}' })), "zh-CN")
  assert.equal(resolveLanguage(workspace({ demo: '{"auto_push": true}' })), "zh-CN")
  assert.equal(resolveLanguage(workspace({ demo: '{"user_language": 7}' })), "zh-CN")
  assert.equal(resolveLanguage(workspace({ demo: "{not json" })), "zh-CN")
  assert.equal(resolveLanguage(workspace({ demo: null })), "zh-CN")
  assert.equal(resolveLanguage(join(tmpdir(), "no-such-dir-goal-cron")), "zh-CN")
  const mixed = workspace({ a: '{"user_language":"en"}', b: '{"user_language":"zh-CN"}' })
  assert.equal(resolveLanguage(mixed), "zh-CN") // disagreement without a prefix → default
  assert.equal(resolveLanguage(mixed, "a"), "en") // the session's own milestone wins
})
