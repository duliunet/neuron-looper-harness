import test from "node:test"
import assert from "node:assert/strict"
import {
  createContinuationGuard,
  createMutex,
  goalPrompt,
  goalSystemReminder,
  nextCronTime,
  normalizeMaxRounds,
  parseCron,
  parseGoalCommand,
  parseLoopCommand,
  shouldFire,
} from "./core.js"

test("goal command distinguishes control actions and goal text", () => {
  assert.deepEqual(parseGoalCommand(""), { action: "help" })
  assert.deepEqual(parseGoalCommand("status"), { action: "status" })
  assert.deepEqual(parseGoalCommand("replace 新目标"), { action: "replace", goal: "新目标" })
  assert.deepEqual(parseGoalCommand("完成登录修复"), { action: "start", goal: "完成登录修复" })
})

test("max rounds is bounded", () => {
  assert.equal(normalizeMaxRounds(undefined), 20)
  assert.equal(normalizeMaxRounds(5), 5)
  assert.throws(() => normalizeMaxRounds(0), /1–100/)
  assert.throws(() => normalizeMaxRounds(101), /1–100/)
})

test("minute cron accepts manager schedules", () => {
  assert.deepEqual(parseCron("*/10 * * * *"), { type: "every", interval: 10 })
  assert.deepEqual(parseCron("7,37 * * * *"), { type: "minutes", minutes: [7, 37] })
  assert.throws(() => parseCron("0 3 * * *"), /只支持分钟级/)
})

test("next cron time advances to the next matching minute", () => {
  const base = new Date("2026-10-18T10:31:45+08:00").getTime()
  assert.equal(new Date(nextCronTime("*/10 * * * *", base)).toISOString(), "2026-10-18T02:40:00.000Z")
  assert.equal(new Date(nextCronTime("7,37 * * * *", base)).toISOString(), "2026-10-18T02:37:00.000Z")
})

test("goal prompt requires explicit completion evidence", () => {
  const prompt = goalPrompt("完成测试", 2, 20)
  assert.match(prompt, /\[goal-loop 2\/20\]/)
  assert.match(prompt, /goal_complete/)
  assert.match(prompt, /goal_pause/)
  for (const text of [prompt, goalSystemReminder("完成测试", 2, 20)]) {
    assert.match(text, /冒烟\+部署绿后立即填切片出口清单（testify\/smoke\/deploy\/review\/plan\//)
    assert.match(text, /gate\.sh slice 可选/)
    assert.match(text, /已完成 x\/y≈p%（剩 n 项）· 下一步/)
  }
})

test("continuation guard is shared across plugin instances in one process", () => {
  const scope = {}
  const first = createContinuationGuard(scope)
  const second = createContinuationGuard(scope)
  assert.equal(first.tryEnter("ses_x"), true)
  assert.equal(second.tryEnter("ses_x"), false)
  first.leave("ses_x")
  assert.equal(second.tryEnter("ses_x"), true)
  second.leave("ses_x")
})

test("loop command parses schedule and keeps the task verbatim", () => {
  assert.deepEqual(parseLoopCommand(""), { action: "help" })
  assert.deepEqual(parseLoopCommand("list"), { action: "list" })
  assert.deepEqual(parseLoopCommand("stop abc123"), { action: "stop", id: "abc123" })
  assert.deepEqual(parseLoopCommand("10m 检查构建"), { action: "create", cron: "*/10 * * * *", prompt: "检查构建" })
  assert.deepEqual(parseLoopCommand("7,37 * * * * 汇总日志"), { action: "create", cron: "7,37 * * * *", prompt: "汇总日志" })
  assert.match(parseLoopCommand("0 3 * * * 任务").message, /只支持分钟级/)
  assert.match(parseLoopCommand("10m").message, /用法/)
})

test("a cron slot already consumed by another instance is not fired again", () => {
  const now = 1_000_000
  assert.equal(shouldFire({ nextAt: now - 5 }, now), true)
  assert.equal(shouldFire({ nextAt: now + 60_000 }, now), false)
})

test("cron mutex serializes the same job across plugin instances", async () => {
  const scope = {}
  const first = createMutex(scope)
  const second = createMutex(scope)
  const order = []
  let release
  const gate = new Promise((resolve) => (release = resolve))
  const running = first("job-1", async () => {
    order.push("first-start")
    await gate
    order.push("first-end")
  })
  const waiting = second("job-1", async () => {
    order.push("second")
  })
  await new Promise((resolve) => setTimeout(resolve, 0))
  order.push("release")
  release()
  await Promise.all([running, waiting])
  assert.deepEqual(order, ["first-start", "release", "first-end", "second"])
})
