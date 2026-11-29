import { createHash } from "node:crypto"
import { checkpointDecision, checkpointText, compactionRecoveryText, createCheckpoint, createCompactionRecovery, createMilestoneTracker, looksLikeMilestone, looksLikeRecoverySkill, parseCheckpointEvery, parseCheckpointScope } from "./checkpoint.js"
import { createEntryPack, mentionPrefix } from "./entry-pack.js"
import { runSliceGate, sliceRefusal } from "./slice-check.js"
import { formatTime, resolveLanguage, strings } from "./i18n.js"
import {
  DEFAULT_GOAL_ROUNDS,
  JOB_TTL_MS,
  createContinuationGuard,
  createJobID,
  createMutex,
  formatGoal,
  formatJobs,
  goalPrompt,
  goalSystemReminder,
  nextCronTime,
  normalizeMaxRounds,
  parseCron,
  parseGoalCommand,
  parseLoopCommand,
  SERVER_KEY,
  serverIdentity,
  shouldFire,
} from "./core.js"

const EMPTY_INPUT = { type: "object", properties: {}, additionalProperties: false }
const GOAL_PREFIX = "goal/"
const CRON_PREFIX = "cron/"
const SERVER_IDENTITY = serverIdentity()

const textResult = (content) => ({ content })
const errorText = (error) => error instanceof Error ? error.message : String(error)

// Write injections as a trailing message, never as a system part: `system` is
// messages[0], so one extra part there rewrites the head of every request and
// drops the provider's whole prompt-cache prefix (and drops it again on the turn
// that removes it). A tail message keeps the prefix up to the previous turn's end.
// `role` defaults to user for checkpoints/goals (the model must answer them);
// the entry pack uses `system` so it reads as a context snapshot, not a user turn.
// Fallback only for a host event without `messages`: a system part (costs the cache
// prefix, but the text is not lost); an event with neither is left untouched.
const injectTail = (event, text, role = "user") => {
  if (Array.isArray(event.messages)) event.messages.push({ role, content: [{ type: "text", text }] })
  else if (Array.isArray(event.system)) event.system.push({ type: "text", text })
}

const milestonePrefixOf = (text) => {
  const value = typeof text === "string" ? text : ""
  const hit = value.match(/^([a-z0-9][a-z0-9-]*)-looper-milestone$/) ||
    value.match(/<skill_content\s+name="([a-z0-9][a-z0-9-]*)-looper-milestone"/i) ||
    value.match(/@([a-z0-9][a-z0-9-]*)-looper-milestone\b/i)
  return hit ? hit[1].toLowerCase() : ""
}


// One diagnostic line per session and reason; the hint names the actual fix so a
// plain session without looper docs is not told to create files it never needs.
const entryPackHint = (reason) => {
  switch (reason) {
    case "ambiguous-prefix":
      return "多个 .active-spec 指针；设置 .vscode/docs/.active-prefix 或 NEURON_LOOPER_PREFIX。"
    case "pinned-prefix-not-found":
      return "NEURON_LOOPER_PREFIX 指向的前缀没有 .active-spec。"
    case "invalid-pointer":
      return "指针指向的 spec 不存在。"
    case "spec-locked":
      return "This spec is held by another live session; wait for its lease to expire, or take it over with spec-lock.sh acquire --force after agreeing with the holder."
    case "docs-not-found":
      return "本工作区没有 .vscode/docs；非 looper 会话可忽略。"
    case "no-pointers":
      return "本工作区没有 .active-spec 指针；非 looper 会话可忽略。"
    default:
      return "运行 entry-pack.js inspect 诊断。"
  }
}

export default {
  id: "neuron.looper",
  async setup(ctx) {
    const disposers = []
    const timers = new Map()
    const continuationGuard = createContinuationGuard()
    const cronMutex = createMutex()
    const controller = new AbortController()
    const goalKey = (sessionID) => `${GOAL_PREFIX}${sessionID}`
    const cronKey = (id) => `${CRON_PREFIX}${id}`
    const readGoal = (sessionID) => ctx.storage.get(goalKey(sessionID))
    const writeGoal = (goal) => ctx.storage.set(goalKey(goal.sessionID), goal)
    const removeGoal = (sessionID) => ctx.storage.remove(goalKey(sessionID))
    const notify = (sessionID, text) => ctx.session.synthetic({ sessionID, text })
    const sessionDirs = new Map()
    // user_language from the milestone's looper-project block; read per command (small file), never throws.
    const langOf = (sessionID) => resolveLanguage(sessionDirs.get(sessionID) ?? ctx.directory ?? ctx.worktree ?? process.cwd(), milestonePrefixes.get(sessionID) ?? "")
    const sOf = (sessionID) => strings(langOf(sessionID))
    const checkpoint = createCheckpoint({ every: parseCheckpointEvery() })
    const checkpointScope = parseCheckpointScope()
    const milestones = createMilestoneTracker()
    const recoverySessions = createMilestoneTracker()
    const compactionRecovery = createCompactionRecovery()
    const skillCalls = new Set()
    const packsInjected = new Map()
    const milestonePrefixes = new Map()
    const entryWarnings = new Map()
    const construction = /施工中/
    const entryPack = createEntryPack()
    const ACTIVE_KEY = "looper:active:"
    const loadActive = async (sessionID) => {
      if (!sessionID) return null
      try {
        return await ctx.storage.get(`${ACTIVE_KEY}${sessionID}`)
      } catch {
        return null
      }
    }
    const saveActive = async (sessionID, patch) => {
      if (!sessionID) return
      try {
        const current = (await loadActive(sessionID)) ?? {}
        await ctx.storage.set(`${ACTIVE_KEY}${sessionID}`, { ...current, ...patch, at: Date.now() })
      } catch {}
    }

    const startGoal = async (sessionID, goalText, maxRounds = DEFAULT_GOAL_ROUNDS, replace = false) => {
      const current = await readGoal(sessionID)
      if (current && !replace) throw new Error(sOf(sessionID).goalExists)
      const now = Date.now()
      const goal = {
        sessionID,
        goal: goalText.trim(),
        status: "active",
        round: 1,
        maxRounds: normalizeMaxRounds(maxRounds, langOf(sessionID)),
        createdAt: now,
        updatedAt: now,
      }
      if (!goal.goal) throw new Error(sOf(sessionID).goalEmpty)
      await writeGoal(goal)
      await notify(sessionID, sOf(sessionID).goalStarted(goal.maxRounds, goal.goal))
      await ctx.session.prompt({
        sessionID,
        text: goalPrompt(goal.goal, goal.round, goal.maxRounds),
        metadata: { neuronLooper: "goal", round: goal.round },
        delivery: "queue",
      })
      return goal
    }

    // 切片出口门禁：只有能解析到 spec 且找到切片记录时才检查；否则静默放行。
    const sliceGate = ctx.sliceGate ?? runSliceGate
    const sliceBlock = (sessionID) => {
      try {
        const dir = sessionDirs.get(sessionID) ?? ctx.directory ?? ctx.worktree
        if (!dir) return null
        const info = entryPack.inspect(dir, milestonePrefixes.get(sessionID) ?? "", sessionID)
        return info?.specPath ? sliceGate(info.specPath) : null
      } catch {
        return null
      }
    }

    const pauseGoal = async (sessionID, reason = "用户暂停") => {
      const goal = await readGoal(sessionID)
      if (!goal) throw new Error("当前会话没有 goal")
      const paused = { ...goal, status: "paused", reason, updatedAt: Date.now() }
      await writeGoal(paused)
      return paused
    }

    const resumeGoal = async (sessionID) => {
      const goal = await readGoal(sessionID)
      if (!goal) throw new Error("当前会话没有 goal")
      if (goal.status === "active") return goal
      const resumed = { ...goal, status: "active", reason: undefined, updatedAt: Date.now() }
      await writeGoal(resumed)
      await ctx.session.prompt({
        sessionID,
        text: goalPrompt(resumed.goal, resumed.round, resumed.maxRounds),
        metadata: { neuronLooper: "goal-resume", round: resumed.round },
        delivery: "queue",
      })
      return resumed
    }

    const stopGoal = async (sessionID) => {
      const goal = await readGoal(sessionID)
      if (!goal) return false
      await removeGoal(sessionID)
      try {
        await ctx.session.interrupt({ sessionID, resume: false })
      } catch {
        // The session may already be idle; the goal is already removed.
      }
      return true
    }

    const continueGoal = async (sessionID, eventID) => {
      if (!continuationGuard.tryEnter(sessionID)) return
      try {
        const goal = await readGoal(sessionID)
        if (!goal || goal.status !== "active" || goal.lastEventID === eventID) return
        if (goal.round >= goal.maxRounds) {
          await writeGoal({
            ...goal,
            status: "paused",
            reason: `达到最大轮数 ${goal.maxRounds}`,
            lastEventID: eventID,
            updatedAt: Date.now(),
          })
          await notify(sessionID, sOf(sessionID).goalMaxRounds(goal.maxRounds))
          return
        }
        const next = {
          ...goal,
          round: goal.round + 1,
          lastEventID: eventID,
          updatedAt: Date.now(),
        }
        await writeGoal(next)
        await ctx.session.prompt({
          sessionID,
          text: goalPrompt(next.goal, next.round, next.maxRounds),
          metadata: { neuronLooper: "goal", round: next.round },
          delivery: "queue",
        })
      } catch (error) {
        await pauseGoal(sessionID, `自动续投失败：${errorText(error)}`).catch(() => {})
        await notify(sessionID, sOf(sessionID).goalAutoFail(errorText(error))).catch(() => {})
      } finally {
        continuationGuard.leave(sessionID)
      }
    }

    const clearTimer = (id) => {
      const timer = timers.get(id)
      if (timer) clearTimeout(timer)
      timers.delete(id)
    }

    const scheduleJob = (job) => {
      clearTimer(job.id)
      if (!job.active) return
      const delay = Math.max(0, Math.min(job.nextAt - Date.now(), 2_147_000_000))
      timers.set(job.id, setTimeout(() => void fireJob(job.id), delay))
    }

    const fireJob = async (id) => {
      clearTimer(id)
      await cronMutex(id, async () => {
        const job = await ctx.storage.get(cronKey(id))
        if (!job || !job.active) return
        const now = Date.now()
        if (!shouldFire(job, now)) {
          scheduleJob(job)
          return
        }
        if (job.expiresAt <= now) {
          await ctx.storage.remove(cronKey(id))
          return
        }
        const next = job.recurring ? { ...job, nextAt: nextCronTime(job.cron, now), lastFiredAt: now } : undefined
        if (next) {
          await ctx.storage.set(cronKey(id), next)
          scheduleJob(next)
        } else {
          await ctx.storage.remove(cronKey(id))
        }
        try {
          await ctx.session.prompt({
            sessionID: job.sessionID,
            text: job.prompt,
            metadata: { neuronLooper: "cron", jobID: job.id },
            delivery: "queue",
          })
        } catch (error) {
          if (next) {
            await ctx.storage.set(cronKey(id), { ...next, lastError: errorText(error) })
          }
        }
      })
    }

    const createCron = async ({ sessionID, cron, prompt, recurring = true, name }) => {
      parseCron(cron, langOf(sessionID))
      if (!prompt.trim()) throw new Error("prompt 不能为空")
      const now = Date.now()
      const job = {
        id: createJobID(),
        sessionID,
        name: name?.trim() || undefined,
        cron: cron.trim(),
        prompt: prompt.trim(),
        recurring,
        active: true,
        createdAt: now,
        nextAt: nextCronTime(cron, now),
        expiresAt: now + JOB_TTL_MS,
      }
      await ctx.storage.set(cronKey(job.id), job)
      scheduleJob(job)
      return job
    }

    const listCron = async (sessionID) => {
      const jobs = []
      let after
      do {
        const page = await ctx.storage.scan({ prefix: CRON_PREFIX, after, limit: 100 })
        jobs.push(...page.entries.map((entry) => entry.value).filter((job) => job.sessionID === sessionID))
        after = page.next
      } while (after)
      return jobs.sort((a, b) => a.createdAt - b.createdAt)
    }

    const deleteCron = async (sessionID, id) => {
      const job = await ctx.storage.get(cronKey(id))
      if (!job || job.sessionID !== sessionID) return false
      clearTimer(id)
      await ctx.storage.remove(cronKey(id))
      return true
    }

    const restoreCron = async () => {
      let after
      do {
        const page = await ctx.storage.scan({ prefix: CRON_PREFIX, after, limit: 100 })
        for (const entry of page.entries) {
          const job = entry.value
          if (!job.active || job.expiresAt <= Date.now()) {
            await ctx.storage.remove(entry.key)
            continue
          }
          if (job.nextAt <= Date.now()) {
            await ctx.storage.set(entry.key, { ...job, nextAt: Date.now() })
            scheduleJob({ ...job, nextAt: Date.now() })
          } else {
            scheduleJob(job)
          }
        }
        after = page.next
      } while (after)
    }

    const pauseRestoredGoals = async () => {
      const stored = await ctx.storage.get(SERVER_KEY)
      if (stored === SERVER_IDENTITY) return
      await ctx.storage.set(SERVER_KEY, SERVER_IDENTITY)
      let after
      do {
        const page = await ctx.storage.scan({ prefix: GOAL_PREFIX, after, limit: 100 })
        for (const entry of page.entries) {
          const goal = entry.value
          if (goal.status !== "active") continue
          await ctx.storage.set(entry.key, {
            ...goal,
            status: "paused",
            reason: "OpenCode 服务或插件已重载，请用 /goal resume 确认继续",
            updatedAt: Date.now(),
          })
        }
        after = page.next
      } while (after)
    }

    const commandRegistration = await ctx.command.transform((editor) => {
      editor.add({
        name: "goal",
        description: "持续推进目标，直到模型调用 goal_complete 或手动停止",
        execute: async ({ sessionID, prompt }) => {
          const lang = langOf(sessionID)
          const s = strings(lang)
          const parsed = parseGoalCommand(prompt.text, lang)
          try {
            if (parsed.action === "help") {
              await notify(sessionID, s.usageGoal)
            } else if (parsed.action === "status") {
              await notify(sessionID, formatGoal(await readGoal(sessionID), lang))
            } else if (parsed.action === "pause") {
              await notify(sessionID, formatGoal(await pauseGoal(sessionID), lang))
            } else if (parsed.action === "resume") {
              await notify(sessionID, s.goalResumed((await resumeGoal(sessionID)).goal))
            } else if (parsed.action === "stop") {
              await notify(sessionID, await stopGoal(sessionID) ? s.goalStopped : s.noGoal)
            } else if (parsed.action === "replace") {
              await startGoal(sessionID, parsed.goal, DEFAULT_GOAL_ROUNDS, true)
            } else if (parsed.action === "error") {
              await notify(sessionID, parsed.message)
            } else {
              await startGoal(sessionID, parsed.goal)
            }
          } catch (error) {
            await notify(sessionID, s.goalFailed(errorText(error)))
          }
        },
      })
      editor.add({
        name: "loop",
        description: "通用定时任务：按 cron 重复投递任务文本，不附加任何 skill",
        execute: async ({ sessionID, prompt }) => {
          const lang = langOf(sessionID)
          const s = strings(lang)
          const parsed = parseLoopCommand(prompt.text, lang)
          try {
            if (parsed.action === "help") {
              await notify(sessionID, s.usageLoop)
            } else if (parsed.action === "error") {
              await notify(sessionID, parsed.message)
            } else if (parsed.action === "list") {
              await notify(sessionID, formatJobs(await listCron(sessionID), lang))
            } else if (parsed.action === "stop") {
              await notify(sessionID, await deleteCron(sessionID, parsed.id) ? s.loopDeleted(parsed.id) : s.loopNotFound(parsed.id))
            } else {
              const job = await createCron({ sessionID, cron: parsed.cron, prompt: parsed.prompt })
              await notify(sessionID, s.loopCreated(job.id, job.cron, formatTime(job.nextAt, lang)))
            }
          } catch (error) {
            await notify(sessionID, s.loopFailed(errorText(error)))
          }
        },
      })
    })
    disposers.push(() => commandRegistration.dispose())

    const toolRegistration = await ctx.tool.transform((editor) => {
      editor.add({
        name: "goal_start",
        description: "Start a self-continuing goal in the current session. Only use when the user explicitly asks for /goal.",
        input: {
          type: "object",
          properties: {
            goal: { type: "string" },
            maxRounds: { type: "integer", minimum: 1, maximum: 100 },
            replace: { type: "boolean" },
          },
          required: ["goal"],
          additionalProperties: false,
        },
        execute: async (input, context) => textResult(JSON.stringify(await startGoal(context.sessionID, input.goal, input.maxRounds, input.replace))),
      })
      editor.add({
        name: "goal_status",
        description: "Show the current session goal status.",
        input: EMPTY_INPUT,
        execute: async (_input, context) => textResult(formatGoal(await readGoal(context.sessionID))),
      })
      editor.add({
        name: "goal_stop",
        description: "Stop the current session goal. Only use when the user explicitly asks to stop it.",
        input: EMPTY_INPUT,
        execute: async (_input, context) => textResult(await stopGoal(context.sessionID) ? "goal 已停止" : "当前会话没有 goal"),
      })
      editor.add({
        name: "goal_pause",
        description: "Pause automatic goal continuation when user input, permission, or a design decision is required.",
        input: {
          type: "object",
          properties: {
            reason: { type: "string" },
            slice_unfinished: { type: "boolean", description: "true when pausing mid-slice (the slice is not done yet); skips the slice exit gate" },
          },
          required: ["reason"],
          additionalProperties: false,
        },
        execute: async (input, context) => {
          const blocked = input.slice_unfinished ? null : sliceBlock(context.sessionID)
          if (blocked) return textResult(sliceRefusal("goal_pause", blocked) + "\n（切片未完成就暂停：带 slice_unfinished=true 重试。）")
          return textResult(formatGoal(await pauseGoal(context.sessionID, input.reason)))
        },
      })
      editor.add({
        name: "goal_complete",
        description: "Mark the current session goal complete only after its objective and verification conditions are satisfied.",
        input: {
          type: "object",
          properties: {
            summary: { type: "string" },
            evidence: { type: "string" },
          },
          required: ["summary", "evidence"],
          additionalProperties: false,
        },
        execute: async (input, context) => {
          const goal = await readGoal(context.sessionID)
          if (!goal) return textResult("当前会话没有 goal")
          const blocked = sliceBlock(context.sessionID)
          if (blocked) return textResult(sliceRefusal("goal_complete", blocked))
          await removeGoal(context.sessionID)
          return textResult(`goal 已完成\n摘要：${input.summary}\n证据：${input.evidence}`)
        },
      })
      editor.add({
        name: "CronCreate",
        description: "Create a session-scoped recurring cron job for neuron-looper-manager. Supports minute cron such as */10 * * * * and 7,37 * * * *. Jobs expire after 7 days.",
        input: {
          type: "object",
          properties: {
            cron: { type: "string" },
            prompt: { type: "string" },
            recurring: { type: "boolean" },
            name: { type: "string" },
          },
          required: ["cron", "prompt"],
          additionalProperties: false,
        },
        execute: async (input, context) => textResult(JSON.stringify(await createCron({ ...input, sessionID: context.sessionID }))),
      })
      editor.add({
        name: "CronList",
        description: "List session-scoped cron jobs created by CronCreate.",
        input: EMPTY_INPUT,
        execute: async (_input, context) => textResult(formatJobs(await listCron(context.sessionID))),
      })
      editor.add({
        name: "CronDelete",
        description: "Delete a session-scoped cron job. Stop means stop: delete it before reporting.",
        input: {
          type: "object",
          properties: { id: { type: "string" } },
          required: ["id"],
          additionalProperties: false,
        },
        execute: async (input, context) => textResult(await deleteCron(context.sessionID, input.id) ? `已删除 job ${input.id}` : `未找到 job ${input.id}`),
      })
    })
    disposers.push(() => toolRegistration.dispose())

    const contextRegistration = await ctx.session.hook("context", async (event) => {
      if (event.sessionID) {
        const saved = await loadActive(event.sessionID)
        if (saved?.milestone) milestones.mark(event.sessionID)
        if (saved?.recovery) recoverySessions.mark(event.sessionID)
      }
      const sessionDir = sessionDirs.get(event.sessionID)
      // 本轮 @<prefix>-looper-milestone / skill 名优先于 workspace 的 .active-prefix；
      // skill 工具调用没有用户文本，回退到本次会话激活过的 milestone 前缀。
      const mention = mentionPrefix(event.messages) || milestonePrefixes.get(event.sessionID) || ""
      const looperSession = milestones.has(event.sessionID) || recoverySessions.has(event.sessionID) || Boolean(mention)
      const goal = await readGoal(event.sessionID)
      if (goal && goal.status === "active") {
        injectTail(event, goalSystemReminder(goal.goal, goal.round, goal.maxRounds))
      }
      // 只有 looper 会话才注入全量进场包；普通会话拿默认指针的包只会被误导。
      const pack = looperSession ? entryPack.render(sessionDir, mention, event.sessionID) : null
      if (pack) {
        const signature = createHash("sha1").update(pack).digest("hex")
        if (packsInjected.get(event.sessionID) !== signature) {
          injectTail(event, pack, "system")
          packsInjected.set(event.sessionID, signature)
        }
      } else if (sessionDir) {
        let info = { reason: "unknown" }
        try {
          info = entryPack.inspect(sessionDir, mention, event.sessionID)
        } catch {}
        const reason = info.reason ?? "unknown"
        const key = `${event.sessionID}:${reason}`
        // A plain session in an unrelated directory must stay silent: this plugin is
        // installed globally. Warn a looper session about anything, and any session
        // about a pointer that exists but is ambiguous or broken.
        const pointerProblem = reason === "ambiguous-prefix" || reason === "pinned-prefix-not-found" || reason === "invalid-pointer"
        if (reason !== "ready" && !entryWarnings.has(key) && (looperSession || pointerProblem)) {
          entryWarnings.set(key, true)
          const candidates = info.candidates?.length ? `（候选: ${info.candidates.join(" / ")}）` : ""
          injectTail(event, `[entry-pack] ${reason}${candidates}：本轮未注入；${entryPackHint(reason)}`)
        }
      }
      compactionRecovery.observe(event.sessionID, event.messages, recoverySessions.has(event.sessionID))
      if (compactionRecovery.take(event.sessionID)) {
        packsInjected.delete(event.sessionID)
        injectTail(event, compactionRecoveryText())
      }
      const pending = checkpoint.peek(event.sessionID)
      if (pending !== null) {
        const status = entryPack.status(sessionDir, mention, event.sessionID)
        const decision = checkpointDecision({
          armed: pending,
          active: milestones.has(event.sessionID),
          scope: checkpointScope,
          status,
          construction,
          every: checkpoint.every,
        })
        if (decision === "inject") {
          checkpoint.take(event.sessionID)
          injectTail(event, checkpointText(pending, checkpoint.every))
        } else if (decision === "drop") {
          // Armed outside the loop: consume it so it cannot burst in later.
          checkpoint.take(event.sessionID)
        }
      }
    })
    disposers.push(() => contextRegistration.dispose())

    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          const busSessionID = event?.data?.sessionID
          const busDirectory = event?.location?.directory
          const skillCallKey = `${busSessionID ?? ""}:${event?.data?.id ?? ""}`
          if (busSessionID && busDirectory) sessionDirs.set(busSessionID, busDirectory)
          if (event.type === "session.deleted" || event.type === "session.archived") {
            if (busSessionID) {
              const dir = sessionDirs.get(busSessionID)
              sessionDirs.delete(busSessionID)
              checkpoint.reset(busSessionID)
              milestones.drop(busSessionID)
              recoverySessions.drop(busSessionID)
              compactionRecovery.drop(busSessionID)
              packsInjected.delete(busSessionID)
              milestonePrefixes.delete(busSessionID)
              // The session boundary is the one moment the lock can be released
              // without a CLI call; without a directory the resolver falls back to
              // the docs root it last used for this session.
              entryPack.release(dir, busSessionID)
              if (dir) entryPack.drop(dir)
              for (const key of [...entryWarnings.keys()]) if (key.startsWith(`${busSessionID}:`)) entryWarnings.delete(key)
              for (const key of [...skillCalls]) if (key.startsWith(`${busSessionID}:`)) skillCalls.delete(key)
              await ctx.storage.remove(`${ACTIVE_KEY}${busSessionID}`).catch(() => {})
            }
            continue
          }
          if (event.type === "session.skill.activated") {
            const id = event?.data?.id
            if (looksLikeMilestone(id)) {
              milestones.mark(busSessionID)
              const prefix = milestonePrefixOf(id)
              if (prefix) milestonePrefixes.set(busSessionID, prefix)
              await saveActive(busSessionID, { milestone: true })
            }
            if (looksLikeRecoverySkill(id)) {
              recoverySessions.mark(busSessionID)
              await saveActive(busSessionID, { recovery: true })
            }
          }
          compactionRecovery.note(event.type, busSessionID, recoverySessions.has(busSessionID), event?.data?.text, event?.data?.providerContext?.messages)
          if (event.type === "session.tool.called") {
            checkpoint.noteToolCall(busSessionID)
            const input = event?.data?.input
            const called = typeof input?.name === "string" ? input.name :
              skillCalls.has(skillCallKey) && typeof input?.id === "string" ? input.id : event?.data?.name
            if (looksLikeMilestone(called)) {
              milestones.mark(busSessionID)
              const prefix = milestonePrefixOf(called)
              if (prefix) milestonePrefixes.set(busSessionID, prefix)
              await saveActive(busSessionID, { milestone: true })
            }
            if (looksLikeRecoverySkill(called)) {
              recoverySessions.mark(busSessionID)
              await saveActive(busSessionID, { recovery: true })
            }
            skillCalls.delete(skillCallKey)
          }
          // Skill arguments may arrive before `called`; catch the invocation from the
          // input stream as well so a slow parse cannot hide the loop from the gate.
          if (event.type === "session.tool.input.started") {
            if (event?.data?.name === "skill") skillCalls.add(skillCallKey)
          } else if (event.type === "session.tool.input.ended") {
            if (skillCalls.has(skillCallKey)) {
              if (looksLikeMilestone(event?.data?.text)) {
                milestones.mark(busSessionID)
                const prefix = milestonePrefixOf(event?.data?.text)
                if (prefix) milestonePrefixes.set(busSessionID, prefix)
                await saveActive(busSessionID, { milestone: true })
              }
              if (looksLikeRecoverySkill(event?.data?.text)) {
                recoverySessions.mark(busSessionID)
                await saveActive(busSessionID, { recovery: true })
              }
            }
          } else if (event.type === "session.tool.success" || event.type === "session.tool.error" || event.type === "session.tool.failed") {
            skillCalls.delete(skillCallKey)
          }
          if (event.type === "session.execution.succeeded") {
            void continueGoal(event.data.sessionID, event.id)
          } else if (event.type === "session.execution.failed") {
            void pauseGoal(event.data.sessionID, `模型执行失败：${event.data.error?.message ?? "未知错误"}`).catch(() => {})
          } else if (event.type === "session.execution.interrupted") {
            void pauseGoal(event.data.sessionID, `模型执行被中断：${event.data.reason}`).catch(() => {})
          }
        }
      } catch (error) {
        if (!controller.signal.aborted) console.error("[neuron.looper] event stream failed", error)
      }
    })()

    await pauseRestoredGoals()
    await restoreCron()
    return async () => {
      controller.abort()
      for (const id of timers.keys()) clearTimer(id)
      sessionDirs.clear()
      checkpoint.reset()
      milestones.reset()
      recoverySessions.reset()
      compactionRecovery.reset()
      skillCalls.clear()
      entryWarnings.clear()
      entryPack.reset()
      await Promise.allSettled([...disposers].reverse().map((dispose) => dispose()))
    }
  },
}
