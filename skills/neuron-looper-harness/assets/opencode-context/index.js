import { createHash } from "node:crypto"
import { checkpointDecision, checkpointText, compactionRecoveryText, createCheckpoint, createCompactionRecovery, createMilestoneTracker, looksLikeMilestone, looksLikeRecoverySkill, parseCheckpointEvery, parseCheckpointScope } from "./checkpoint.js"
import { createEntryPack, mentionPrefix } from "./entry-pack.js"

// Write injections as a trailing message, never as a system part: `system` is
// messages[0], so one extra part there rewrites the head of every request and
// drops the provider's whole prompt-cache prefix (and drops it again on the turn
// that removes it). A tail message keeps the prefix up to the previous turn's end.
// `role` defaults to user for checkpoints (the model must answer them);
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
      return "Multiple .active-spec pointers; set .vscode/docs/.active-prefix or NEURON_LOOPER_PREFIX."
    case "pinned-prefix-not-found":
      return "NEURON_LOOPER_PREFIX points at a prefix with no .active-spec."
    case "invalid-pointer":
      return "The pointer does not point at an existing spec."
    case "spec-locked":
      return "This spec is held by another live session; wait for its lease to expire, or take it over with `python3 neuron-looper-harness/scripts/spec-lock.py acquire <spec> --force` after agreeing with the holder."
    case "docs-not-found":
      return "This workspace has no .vscode/docs; a non-looper session can ignore this."
    case "no-pointers":
      return "This workspace has no .active-spec pointer; a non-looper session can ignore this."
    default:
      return "Run entry-pack.js inspect to diagnose."
  }
}

export default {
  id: "opencode-context",
  async setup(ctx) {
    const disposers = []
    const controller = new AbortController()
    const sessionDirs = new Map()
    const checkpoint = createCheckpoint({ every: parseCheckpointEvery() })
    const checkpointScope = parseCheckpointScope()
    const milestones = createMilestoneTracker()
    const recoverySessions = createMilestoneTracker()
    const compactionRecovery = createCompactionRecovery()
    const skillCalls = new Set()
    const packsInjected = new Map()
    const milestonePrefixes = new Map()
    const entryWarnings = new Map()
    const hydratedSessions = new Set()
    const inspectSkip = new Map()
    const construction = /施工中/
    const entryPack = createEntryPack()
    const ACTIVE_KEY = "looper:active:"
    const count = (name) => {
      if (ctx.diagnostics && typeof ctx.diagnostics[name] === "number") ctx.diagnostics[name] += 1
    }
    const loadActive = async (sessionID) => {
      if (!sessionID) return null
      count("loadActive")
      try {
        return await ctx.storage.get(`${ACTIVE_KEY}${sessionID}`)
      } catch {
        return null
      }
    }
    const saveActive = async (sessionID, patch) => {
      if (!sessionID || controller.signal.aborted) return
      try {
        const current = (await loadActive(sessionID)) ?? {}
        if (controller.signal.aborted) return
        await ctx.storage.set(`${ACTIVE_KEY}${sessionID}`, { ...current, ...patch, at: Date.now() })
      } catch {}
    }
    const activateSkill = async (sessionID, text) => {
      if (!sessionID || controller.signal.aborted) return
      const patch = {}
      if (looksLikeMilestone(text)) {
        milestones.mark(sessionID)
        const prefix = milestonePrefixOf(text)
        if (prefix) milestonePrefixes.set(sessionID, prefix)
        patch.milestone = true
      }
      if (looksLikeRecoverySkill(text)) {
        recoverySessions.mark(sessionID)
        patch.recovery = true
      }
      if (Object.keys(patch).length) await saveActive(sessionID, patch)
    }
    const dropSessionState = (sessionID) => {
      hydratedSessions.delete(sessionID)
      inspectSkip.delete(sessionID)
      packsInjected.delete(sessionID)
      milestonePrefixes.delete(sessionID)
    }

    const contextRegistration = await ctx.session.hook("context", async (event) => {
      if (event.sessionID && !hydratedSessions.has(event.sessionID)) {
        hydratedSessions.add(event.sessionID)
        const saved = await loadActive(event.sessionID)
        if (saved?.milestone) milestones.mark(event.sessionID)
        if (saved?.recovery) recoverySessions.mark(event.sessionID)
      }
      const sessionDir = sessionDirs.get(event.sessionID)
      // 本轮 @<prefix>-looper-milestone / skill 名优先于 workspace 的 .active-prefix；
      // skill 工具调用没有用户文本，回退到本次会话激活过的 milestone 前缀。
      const mention = mentionPrefix(event.messages) || milestonePrefixes.get(event.sessionID) || ""
      const looperSession = milestones.has(event.sessionID) || recoverySessions.has(event.sessionID) || Boolean(mention)
      // 只有 looper 会话才注入全量进场包；普通会话拿默认指针的包只会被误导。
      const pack = looperSession ? entryPack.render(sessionDir, mention, event.sessionID) : null
      if (pack) {
        const signature = createHash("sha1").update(pack).digest("hex")
        if (packsInjected.get(event.sessionID) !== signature) {
          injectTail(event, pack, "system")
          packsInjected.set(event.sessionID, signature)
        } else {
          // The full pack is unchanged; still inject the compact anchor every turn so the
          // phase and the genome-alignment verdict are always in front of the model.
          const anchor = entryPack.anchor(sessionDir, mention, event.sessionID)
          if (anchor) injectTail(event, anchor, "system")
        }
      } else if (sessionDir) {
        const skipped = inspectSkip.get(event.sessionID)
        const canSkip = !looperSession && skipped && skipped.dir === sessionDir &&
          (skipped.reason === "docs-not-found" || skipped.reason === "no-pointers")
        if (!canSkip) {
          let info = { reason: "unknown" }
          try {
            count("inspect")
            info = entryPack.inspect(sessionDir, mention, event.sessionID)
          } catch {}
          const reason = info.reason ?? "unknown"
          if (!looperSession && (reason === "docs-not-found" || reason === "no-pointers")) {
            inspectSkip.set(event.sessionID, { dir: sessionDir, reason })
          } else {
            inspectSkip.delete(event.sessionID)
          }
          const key = `${event.sessionID}:${reason}`
          // A plain session in an unrelated directory must stay silent: this plugin is
          // installed globally. Warn a looper session about anything, and any session
          // about a pointer that exists but is ambiguous or broken.
          const pointerProblem = reason === "ambiguous-prefix" || reason === "pinned-prefix-not-found" || reason === "invalid-pointer"
          if (reason !== "ready" && !entryWarnings.has(key) && (looperSession || pointerProblem)) {
            entryWarnings.set(key, true)
            const candidates = info.candidates?.length ? ` (candidates: ${info.candidates.join(" / ")})` : ""
            injectTail(event, `[entry-pack] ${reason}${candidates}: not injected this turn; ${entryPackHint(reason)}`)
          }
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

    const eventLoop = (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          if (controller.signal.aborted) break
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
              dropSessionState(busSessionID)
              // The session boundary is the one moment the lock can be released
              // without a CLI call; without a directory the resolver falls back to
              // the docs root it last used for this session.
              entryPack.release(dir, busSessionID)
              if (dir) entryPack.drop(dir)
              for (const key of [...entryWarnings.keys()]) if (key.startsWith(`${busSessionID}:`)) entryWarnings.delete(key)
              for (const key of [...skillCalls]) if (key.startsWith(`${busSessionID}:`)) skillCalls.delete(key)
              if (!controller.signal.aborted) {
                await ctx.storage.remove(`${ACTIVE_KEY}${busSessionID}`).catch(() => {})
              }
            }
            continue
          }
          if (event.type === "session.skill.activated") {
            await activateSkill(busSessionID, event?.data?.id)
          }
          compactionRecovery.note(event.type, busSessionID, recoverySessions.has(busSessionID), event?.data?.text, event?.data?.providerContext?.messages)
          if (event.type === "session.tool.called") {
            checkpoint.noteToolCall(busSessionID)
            const input = event?.data?.input
            const called = typeof input?.name === "string" ? input.name :
              skillCalls.has(skillCallKey) && typeof input?.id === "string" ? input.id : event?.data?.name
            await activateSkill(busSessionID, called)
            skillCalls.delete(skillCallKey)
          }
          // Skill arguments may arrive before `called`; catch the invocation from the
          // input stream as well so a slow parse cannot hide the loop from the gate.
          if (event.type === "session.tool.input.started") {
            if (event?.data?.name === "skill") skillCalls.add(skillCallKey)
          } else if (event.type === "session.tool.input.ended") {
            if (skillCalls.has(skillCallKey)) {
              await activateSkill(busSessionID, event?.data?.text)
            }
          } else if (event.type === "session.tool.success" || event.type === "session.tool.error" || event.type === "session.tool.failed") {
            skillCalls.delete(skillCallKey)
          }
        }
      } catch (error) {
        if (!controller.signal.aborted) console.error("[opencode-context] event stream failed", error)
      }
    })()

    return async () => {
      controller.abort()
      await Promise.allSettled([eventLoop, ...[...disposers].reverse().map((dispose) => dispose())])
      sessionDirs.clear()
      checkpoint.reset()
      milestones.reset()
      recoverySessions.reset()
      compactionRecovery.reset()
      skillCalls.clear()
      entryWarnings.clear()
      packsInjected.clear()
      milestonePrefixes.clear()
      hydratedSessions.clear()
      inspectSkip.clear()
      entryPack.reset()
    }
  },
}
