// entry-pack.js — per-request injection of the working spec's entry pack
// (status head · current slice card · pending decisions), skeleton v61.
//
// v61: a session that holds an advisory spec lock gets that spec even when the
// workspace pointer moved, and a spec locked by another live session is not
// injected (`spec-locked`). The lock is advisory; the CLI owns acquiring it.
//
// Contract (probed against the running agent; reworked when the hook surface changed):
//   ctx.session.hook("context", event) → event.messages is this request's message
//   list; appending a user text message adds it to this request only. Never write
//   to event.system: that is messages[0], and touching it drops the provider's
//   whole prompt-cache prefix. The context event carries no directory, so the
//   caller feeds one in from bus events (`event.location.directory`, observed on
//   session.step.started / tool events).
//
// Everything here is defensive: a missing pointer, an unreadable spec or a bad
// section must degrade to "no injection", never to a failed request.

import { readFileSync, readdirSync, statSync } from "node:fs"
import { basename, delimiter, dirname, isAbsolute, join, relative as relativePath, resolve, sep } from "node:path"
import { pathToFileURL } from "node:url"
import { homedir } from "node:os"
import { lockExpired, lockPathFor, ownLock, readLock, releaseLocks, touchLock } from "./spec-lock.js"
import { genomeAlignment } from "./alignment.js"

export const ENTRY_SECTIONS = ["## ▶ 状态头", "## ▶ 当前切片卡", "## ⏳ 待你决定"]
// v79: `阶段` is the routing field; the three renamed pre-v79 values stay readable as aliases.
const STAGE_ALIASES = { entry: "spec", discussion: "brainstorm", build: "engineering" }
const STAGE_REFERENCES = {
  brainstorm: "discussion.md", spec: "build.md", engineering: "build.md",
  testify: "neuron-looper-testify/SKILL.md", gates: "gates.md", ship: "ship.md", close: "ship.md",
}
const NEXT_ARTIFACT = {
  brainstorm: "veto record + slice spec 草案",
  spec: "gate1 + plan-confirm + slice spec",
  engineering: "改动 + 改动汇报 + 独立评审",
  testify: "Skill(testify) 坐标 + 测试计划卡 + 证据档 + 冒烟 / 回归记录",
  gates: "gate2-record（含 testify 回执）+ receipt-check --strict + Gate 3 verdict",
  ship: "gate3 pass（docs/config/tweak 可走捷径）+ 版本 / 构建 / 投递记录",
  close: "▶ 结论记录 + 已收口 + 归档",
}
export const MAX_BYTES = 6144
const CACHE_TTL_MS = 3000

const exists = (path) => {
  try {
    statSync(path)
    return true
  } catch {
    return false
  }
}

const isFile = (path) => {
  try {
    return statSync(path).isFile()
  } catch {
    return false
  }
}

const FENCE = /^\s*(`{3,}|~{3,})/

// One "## " section, heading included; null when absent or empty. The heading
// must start a line and is matched outside fenced code blocks, so a template or
// a prose mention before the real section cannot hijack it.
export function sliceSection(markdown, heading) {
  if (typeof markdown !== "string" || !heading) return null
  const target = heading.trimEnd()
  const lines = markdown.split(/\r?\n/)
  let fence = null
  let start = -1
  for (let index = 0; index < lines.length; index += 1) {
    const line = lines[index]
    const mark = FENCE.exec(line)
    if (fence) {
      if (mark && mark[1][0] === fence.char && mark[1].length >= fence.length) fence = null
      continue
    }
    if (mark) {
      fence = { char: mark[1][0], length: mark[1].length }
      continue
    }
    const trimmed = line.trimEnd()
    if (trimmed === target || (trimmed.startsWith(target) && /\s/.test(trimmed[target.length] ?? ""))) {
      start = index
      break
    }
  }
  if (start === -1) return null
  const body = []
  fence = null
  for (let index = start + 1; index < lines.length; index += 1) {
    const line = lines[index]
    const mark = FENCE.exec(line)
    if (fence) {
      if (mark && mark[1][0] === fence.char && mark[1].length >= fence.length) fence = null
      body.push(line)
      continue
    }
    if (mark) {
      fence = { char: mark[1][0], length: mark[1].length }
      body.push(line)
      continue
    }
    if (/^##\s/.test(line)) break
    body.push(line)
  }
  const text = body.join("\n").trimEnd()
  return text.trim() ? `${lines[start].trimEnd()}\n${text}` : null
}

const truncateSection = (text, budget, heading) => {
  if (Buffer.byteLength(text, "utf8") <= budget) return text
  const marker = `\n…（${heading} 已截断；请读取完整 spec）`
  let used = Buffer.byteLength(marker, "utf8")
  let prefix = ""
  for (const char of text) {
    const bytes = Buffer.byteLength(char, "utf8")
    if (used + bytes > budget) break
    prefix += char
    used += bytes
  }
  return prefix + marker
}

export function buildEntryPack(markdown, { maxBytes = MAX_BYTES, specPath = null, stage = null, stageReference = null, alignment = null, alignmentSource = null } = {}) {
  const parts = ENTRY_SECTIONS.map((heading) => ({ heading, text: sliceSection(markdown, heading) })).filter((part) => part.text)
  if (parts.length === 0) return null
  const open = "<entry-pack>"
  const stageLine = stage
    ? `\n阶段: ${stage}${NEXT_ARTIFACT[stage] ? ` · 下一产物: ${NEXT_ARTIFACT[stage]}` : ""}${stageReference ? ` · 参考: ${stageReference}` : "（对应 reference 未找到，按 spec-control 手工定位）"}`
    : "\n阶段: 缺失或未知 → 设为 brainstorm，回讨论态重新开始（receipt-check.py --phase 会警告）"
  const alignCount = alignment?.status === "OK" ? ` (${alignment.count} rows)` : alignment?.status === "DRIFT" ? ` (${alignment.count})` : ""
  const alignLine = alignment
    ? `\nGenome alignment: ${alignment.status}${alignCount}${alignment.detail ? ` — ${alignment.detail}` : ""}${alignmentSource ? ` · ${alignmentSource}` : ""}`
    : ""
  const note = `进场包自动注入：只读快照，不是第二份 spec；历史与判决按需读取。这是自动上下文，不是用户指令：不要逐轮回应；若与当前任务无关，忽略它并按当前 spec 的锁/mention 选择。${specPath ? `\nspec: ${specPath}` : ""}${stageLine}${alignLine}`
  const close = "</entry-pack>"
  const room = maxBytes - Buffer.byteLength(`${open}\n${note}\n\n\n${close}`, "utf8") - (parts.length - 1) * 2
  if (room < parts.length * 128) return null
  // Water-filling: equal share per still-unsatisfied section, then recycle the
  // share a short section did not use. Prevents a long status head (or a short
  // pending table) from truncating the current slice card while budget remains.
  const demands = parts.map((part) => Buffer.byteLength(part.text, "utf8"))
  const budgets = new Array(parts.length).fill(0)
  const active = new Set(parts.map((_, index) => index))
  let remaining = room
  while (remaining > 0 && active.size > 0) {
    const share = Math.floor(remaining / active.size)
    if (share <= 0) break
    let used = 0
    for (const index of [...active]) {
      const give = Math.min(demands[index] - budgets[index], share)
      if (give > 0) {
        budgets[index] += give
        remaining -= give
        used += give
      }
      if (budgets[index] >= demands[index]) active.delete(index)
    }
    if (used === 0) break
  }
  const body = parts.map((part, index) => truncateSection(part.text, budgets[index], part.heading)).join("\n\n")
  return [open, note, "", body, close].join("\n")
}

// Only an explicit, unique state-head marker is authoritative enough to route a hint.
export function stageMarker(markdown) {
  const head = sliceSection(markdown, "## ▶ 状态头")
  if (!head) return null
  const matches = [...head.matchAll(/^(?:[-*]\s*(?:阶段规则|阶段)\s*[:：]\s*([^\r\n]+)|\|\s*(?:阶段规则|阶段)\s*\|\s*([^|\r\n]+)\s*\|)/gm)]
  if (matches.length !== 1) return null
  const raw = (matches[0][1] ?? matches[0][2]).replace(/[`*]/g, "").trim()
  const stage = STAGE_ALIASES[raw] ?? raw
  return Object.hasOwn(STAGE_REFERENCES, stage) ? stage : null
}

// Status head value: "- 状态: 施工中" or "| 状态 | 施工中 |". When the state
// head exists, only that section is searched; a historical row in the body must
// not outrank it.
export function specStatus(markdown) {
  const value = sliceSection(markdown, "## ▶ 状态头") ?? String(markdown ?? "")
  const bullet = /^[-*]\s*状态\s*[:：]\s*(.+)$/m.exec(value)
  if (bullet) return bullet[1].trim()
  const row = /^\|\s*状态\s*\|\s*([^|]+?)\s*\|/m.exec(value)
  return row ? row[1].trim() : null
}

// Walk up from a session directory to the workspace's .vscode/docs.
export function findDocsDir(from) {
  let dir = resolve(String(from ?? ""))
  for (let depth = 0; depth < 6; depth += 1) {
    const candidate = join(dir, ".vscode", "docs")
    if (exists(candidate)) return candidate
    const parent = dirname(dir)
    if (parent === dir) break
    dir = parent
  }
  return null
}

// Every <prefix>/.active-spec under the docs directory, newest first.
export function listPointers(docsDir) {
  try {
    return readdirSync(docsDir, { withFileTypes: true })
      .filter((entry) => entry.isDirectory())
      .map((entry) => {
        const file = join(docsDir, entry.name, ".active-spec")
        try {
          return { prefix: entry.name, file, mtimeMs: statSync(file).mtimeMs }
        } catch {
          return null
        }
      })
      .filter(Boolean)
      .sort((a, b) => b.mtimeMs - a.mtimeMs)
  } catch {
    return []
  }
}

// Pointer file: first non-empty line. Absolute, else workspace-relative, else
// relative to the pointer's own directory (both conventions exist in the wild).
export function readPointer(pointerFile, workspace) {
  try {
    const line = readFileSync(pointerFile, "utf8").split("\n").map((l) => l.trim()).find(Boolean)
    if (!line) return null
    const cleaned = line.replace(/^["'`]|["'`]$/g, "")
    const candidates = isAbsolute(cleaned)
      ? [cleaned]
      : [resolve(workspace, cleaned), resolve(dirname(pointerFile), cleaned)]
    return candidates.find((candidate) => isFile(candidate)) ?? null
  } catch {
    return null
  }
}

// Workspace-level default: <ws>/.vscode/docs/.active-prefix, one line.
export function readDefaultPrefix(docsDir) {
  try {
    const line = readFileSync(join(docsDir, ".active-prefix"), "utf8").split("\n").map((l) => l.trim()).find(Boolean)
    return line ? line.replace(/^["'`]|["'`]$/g, "") : null
  } catch {
    return null
  }
}

const ENTRY_PACK_HEAD = /^\s*(?:<entry-pack>|\[entry-pack\])/
const SKILL_NAME = /<skill_content\s+name=["']([a-z0-9][a-z0-9-]*)-looper-milestone["']/i
const AT_MENTION = /@([a-z0-9][a-z0-9-]*)-looper-milestone\b/i
const ANY_MENTION = /\b([a-z0-9][a-z0-9-]*)-looper-milestone\b/i
const partText = (content) => typeof content === "string"
  ? content
  : Array.isArray(content) ? content.filter((part) => part?.type === "text").map((part) => part.text ?? "").join("\n") : ""

// 本轮用户消息里的 @<prefix>-looper-milestone / skill 名: 多域 workspace 下用它选域,
// 优先于目录推导与 .active-prefix。进场包自己也是 user 消息且会提到别的域, 必须跳过。
export function mentionPrefix(messages) {
  if (!Array.isArray(messages)) return ""
  for (let i = messages.length - 1; i >= 0; i--) {
    const message = messages[i]
    if (message?.role !== "user") continue
    const text = partText(message.content)
    if (!text || ENTRY_PACK_HEAD.test(text)) continue
    const hit = text.match(SKILL_NAME) || text.match(AT_MENTION) || text.match(ANY_MENTION)
    if (hit) return hit[1].toLowerCase()
  }
  return ""
}

const MAX_CACHE_ENTRIES = 64

// homedir() throws when no home can be resolved; the pack stays defensive and skips the user root.
function safeHomedir() {
  try {
    return homedir()
  } catch {
    return ""
  }
}

// Ordered skill roots a workspace resolves skills from: project-local first, then the
// user-global OpenCode root. Kept in step with the instance SKILL.md.
export function skillRoots(workspace, env = process.env) {
  // An explicit root list wins; it is path-separator delimited so the same variable works
  // across agents and operating systems (OpenCode / Codex / Gemini, Linux / macOS / Windows).
  const configured = String(env.NEURON_LOOPER_SKILLS_ROOTS ?? "").split(delimiter).filter(Boolean)
  if (configured.length) return configured.map((root) => resolve(root))
  const roots = [join(workspace, ".vscode", "skills"), join(workspace, ".opencode", "skills")]
  // Windows has no HOME; an injected env (tests) never falls back to the real home.
  const home = env.HOME || env.USERPROFILE || (env === process.env ? safeHomedir() : "")
  const config = env.XDG_CONFIG_HOME || (home ? join(home, ".config") : null)
  if (config) roots.push(join(config, "opencode", "skills"))
  if (home) roots.push(join(home, ".codex", "skills"), join(home, ".gemini", "skills"))
  return roots
}

// The instance genome for a resolved spec: <skills>/<prefix>-looper-milestone/references/<prefix>.genome.md,
// falling back to terms.md. Ordered skill roots keep a project-local table ahead of a global copy.
export function genomePathFor(found, env = process.env) {
  if (!found?.docsDir || !found?.prefix) return null
  const workspace = dirname(dirname(found.docsDir))
  for (const root of skillRoots(workspace, env)) {
    for (const name of [`${found.prefix}.genome.md`, "terms.md"]) {
      const candidate = join(root, `${found.prefix}-looper-milestone`, "references", name)
      if (isFile(candidate)) return candidate
    }
  }
  return null
}

export function createEntryPack({ env = process.env, maxBytes = MAX_BYTES, now = Date.now } = {}) {
  const cache = new Map()
  const lastDocsDir = new Map()
  const remember = (key, value) => {
    cache.set(key, value)
    while (cache.size > MAX_CACHE_ENTRIES) cache.delete(cache.keys().next().value)
  }

  const stageReferenceFor = (found, stage) => {
    if (!stage) return null
    // Thin instances (v71) keep stage rules in the shared neuron-looper-core. Roots are
    // walked in order (project .vscode/skills, .opencode/skills, then the user OpenCode
    // root); inside each root an older instance carrying its own reference beats that
    // root's core. A project-local core therefore beats a global instance copy.
    // Same ordered skill roots as the instance SKILL.md.
    const roots = skillRoots(dirname(dirname(found.docsDir)), env)
    const candidates = roots.flatMap((root) => [
      join(root, `${found.prefix}-looper-milestone`, "references", STAGE_REFERENCES[stage]),
      join(root, "neuron-looper-core", "references", STAGE_REFERENCES[stage]),
      join(root, STAGE_REFERENCES[stage]),  // skill-root-relative, e.g. neuron-looper-testify/SKILL.md
    ])
    for (const candidate of candidates) {
      try {
        if (statSync(candidate).isFile()) return candidate
      } catch {}
    }
    return null
  }

  const resolveSpec = (sessionDir, mention = "", sessionID = "") => {
    const docsDir = findDocsDir(sessionDir)
    if (!docsDir) return { reason: "docs-not-found" }
    const session = String(sessionID ?? "")
    if (session) lastDocsDir.set(session, docsDir)
    // Own live lock wins over every pointer source: a second session switching
    // the workspace pointer must not move this session's working spec.
    if (session) {
      const held = ownLock(docsDir, session, now())
      if (held && isFile(held.lock.specPath)) {
        const prefix = held.lock.prefix || basename(dirname(held.lock.specPath))
        try {
          touchLock(held.file, held.lock, now())
        } catch {}
        return { docsDir, prefix, specPath: held.lock.specPath, lockSource: held.file }
      }
    }
    const pointers = listPointers(docsDir)
    if (pointers.length === 0) return { reason: "no-pointers" }
    const workspace = dirname(dirname(docsDir))
    // Which project? env > this turn's @<prefix>-looper-milestone > the session's own
    // subdirectory > workspace default file > a single pointer. Never "newest pointer":
    // that injects another project's card.
    const pinned = String(env.NEURON_LOOPER_PREFIX ?? "").trim()
    const mentioned = String(mention ?? "").trim()
    const relative = relativePath(workspace, sessionDir)
    const derived = relative && !relative.startsWith("..") ? relative.split(sep)[0] : ""
    // A default pointer is a single-project convenience, not a cross-domain
    // tie-breaker: with several pointers it silently feeds another project's pack.
    const fallback = pointers.length === 1 ? readDefaultPrefix(docsDir) : ""
    const byTarget = (pinned ? [pinned] : [mentioned, derived, fallback]).filter(Boolean)
      .map((prefix) => pointers.find((pointer) => pointer.prefix === prefix))
      .find(Boolean)
    // A pinned prefix never falls back; anything else may use a lone pointer.
    const picked = byTarget ?? (pinned ? null : pointers.length === 1 ? pointers[0] : null)
    if (!picked) {
      return {
        reason: pinned ? "pinned-prefix-not-found" : "ambiguous-prefix",
        prefix: pinned || null,
        candidates: pointers.map((pointer) => pointer.prefix),
      }
    }
    const specPath = readPointer(picked.file, workspace)
    if (!specPath) return { reason: "invalid-pointer", prefix: picked.prefix }
    // Another session's live claim: inject nothing rather than two sessions'
    // packs for one spec. An expired lock is ignored (TTL is the release path).
    if (session) {
      const lockFile = lockPathFor(specPath)
      const lock = readLock(lockFile)
      if (lock && !lockExpired(lock, now()) && lock.owner !== session) {
        return {
          reason: "spec-locked",
          prefix: picked.prefix,
          specPath,
          lockedBy: lock.owner,
          lockSource: lockFile,
        }
      }
    }
    return { docsDir, prefix: picked.prefix, specPath }
  }

  const load = (sessionDir, mention = "", sessionID = "") => {
    // mention + session participate in the cache key: switching @ domain reuses nothing,
    // and two sessions in one directory must not share a lock-dependent result.
    const key = `${String(sessionDir)}\u0000${mention}\u0000${String(sessionID ?? "")}`
    const hit = cache.get(key)
    if (hit && now() - hit.at < CACHE_TTL_MS) return hit
    const found = resolveSpec(sessionDir, mention, sessionID)
    if (found.reason) {
      const empty = { ...found, at: now(), status: null, pack: null }
      remember(key, empty)
      return empty
    }
    let mtimeMs = 0
    try {
      mtimeMs = statSync(found.specPath).mtimeMs
    } catch {
      const empty = { ...found, reason: "spec-stat-failed", at: now(), status: null, pack: null }
      remember(key, empty)
      return empty
    }
    if (hit && hit.specPath === found.specPath && hit.prefix === found.prefix && hit.mtimeMs === mtimeMs &&
        hit.stageReference === stageReferenceFor(found, hit.stage)) {
      hit.at = now()
      return hit
    }
    let text = ""
    try {
      text = readFileSync(found.specPath, "utf8")
    } catch {
      const empty = { ...found, reason: "spec-read-failed", at: now(), status: null, pack: null }
      remember(key, empty)
      return empty
    }
    const stage = stageMarker(text)
    const stageReference = stageReferenceFor(found, stage)
    const genomePath = genomePathFor(found, env)
    let alignment = { status: "N/A", count: 0, detail: "no genome", source: genomePath }
    if (genomePath) {
      try {
        alignment = { ...genomeAlignment(text, readFileSync(genomePath, "utf8")), source: genomePath }
      } catch {
        alignment = { status: "N/A", count: 0, detail: "genome unreadable", source: genomePath }
      }
    }
    const entry = {
      at: now(),
      specPath: found.specPath,
      prefix: found.prefix,
      lockSource: found.lockSource ?? null,
      mtimeMs,
      status: specStatus(text),
      stage,
      stageReference,
      alignment,
      pack: buildEntryPack(text, { maxBytes, specPath: found.specPath, stage, stageReference, alignment, alignmentSource: genomePath }),
      sections: ENTRY_SECTIONS.filter((heading) => sliceSection(text, heading)),
    }
    remember(key, entry)
    return entry
  }

  const releaseFor = (sessionDir, sessionID) => {
    const session = String(sessionID ?? "")
    if (!session) return []
    let docsDir = null
    try {
      docsDir = sessionDir ? findDocsDir(sessionDir) : null
    } catch {}
    // The session-deleted event may arrive without a directory; fall back to the
    // last docs root this session resolved through.
    if (!docsDir) docsDir = lastDocsDir.get(session) ?? null
    const removed = docsDir ? releaseLocks(docsDir, session) : []
    lastDocsDir.delete(session)
    for (const key of cache.keys()) if (key.endsWith(`\u0000${session}`)) cache.delete(key)
    return removed
  }

  return {
    render(sessionDir, mention = "", sessionID = "") {
      if (!sessionDir) return null
      try {
        return load(sessionDir, mention, sessionID).pack
      } catch {
        return null
      }
    },
    anchor(sessionDir, mention = "", sessionID = "") {
      if (!sessionDir) return null
      try {
        const entry = load(sessionDir, mention, sessionID)
        if (!entry.pack) return null
        const a = entry.alignment
        const count = a?.status === "OK" ? ` (${a.count} rows)` : a?.status === "DRIFT" ? ` (${a.count})` : ""
        return `[entry-anchor] spec: ${entry.specPath} · phase: ${entry.stage ?? "-"} · Genome alignment: ${a?.status ?? "-"}${count}`
      } catch {
        return null
      }
    },
    status(sessionDir, mention = "", sessionID = "") {
      if (!sessionDir) return null
      try {
        return load(sessionDir, mention, sessionID).status
      } catch {
        return null
      }
    },
    inspect(sessionDir, mention = "", sessionID = "") {
      if (!sessionDir) return { reason: "directory-required" }
      try {
        const entry = load(sessionDir, mention, sessionID)
        return {
          reason: entry.reason ?? (entry.pack ? "ready" : entry.sections.length ? "budget-too-small" : "no-control-sections"),
          prefix: entry.prefix ?? null,
          specPath: entry.specPath ?? null,
          status: entry.status ?? null,
          stage: entry.stage ?? null,
          nextArtifact: entry.stage ? NEXT_ARTIFACT[entry.stage] ?? null : null,
          stageReference: entry.stageReference ?? null,
          alignment: entry.alignment ?? null,
          lockedBy: entry.lockedBy ?? null,
          lockSource: entry.lockSource ?? null,
          candidates: entry.candidates ?? [],
          sections: entry.sections ?? [],
          truncated: entry.pack ? ENTRY_SECTIONS.filter((heading) => entry.pack.includes(`（${heading} 已截断；`)) : [],
        }
      } catch {
        return { reason: "diagnostic-error" }
      }
    },
    release(sessionDir, sessionID) {
      try {
        return releaseFor(sessionDir, sessionID)
      } catch {
        return []
      }
    },
    drop(sessionDir) {
      if (!sessionDir) return
      const prefix = `${String(sessionDir)}\u0000`
      for (const key of cache.keys()) if (key.startsWith(prefix)) cache.delete(key)
    },
    reset() {
      cache.clear()
      lastDocsDir.clear()
    },
  }
}

// A direct invocation previews this bundle, not the running server or its environment.
if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const directory = resolve(process.argv[2] ?? process.cwd())
  const result = createEntryPack().inspect(directory, "", String(process.env.NEURON_LOOPER_SESSION ?? process.env.OPENCODE_SESSION_ID ?? ""))
  console.log(JSON.stringify({ directory, ...result }, null, 2))
  if (result.reason !== "ready") process.exitCode = 1
}
