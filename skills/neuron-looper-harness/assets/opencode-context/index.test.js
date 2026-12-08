import test from "node:test"
import assert from "node:assert/strict"
import { existsSync, mkdirSync, mkdtempSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import plugin from "./index.js"

function createContext() {
  const commands = []
  const tools = []
  const hooks = new Map()
  const prompts = []
  const synthetic = []
  const storage = new Map()
  const registration = () => ({ dispose: async () => {} })
  return {
    commands,
    tools,
    hooks,
    prompts,
    synthetic,
    storage,
    context: {
      command: {
        transform: async (callback) => {
          callback({ add: (command) => commands.push(command) })
          return registration()
        },
      },
      tool: {
        transform: async (callback) => {
          callback({ add: (tool) => tools.push(tool) })
          return registration()
        },
      },
      session: {
        hook: async (name, callback) => {
          hooks.set(name, callback)
          return registration()
        },
        prompt: async (input) => prompts.push(input),
        synthetic: async (input) => synthetic.push(input),
        interrupt: async () => {},
      },
      skill: { list: async () => [{ id: "neuron-looper-manager" }] },
      storage: {
        get: async (key) => storage.get(key),
        set: async (key, value) => storage.set(key, value),
        remove: async (key) => storage.delete(key),
        scan: async ({ prefix }) => ({
          entries: [...storage.entries()]
            .filter(([key]) => key.startsWith(prefix))
            .map(([key, value]) => ({ key, value })),
        }),
      },
      event: {
        subscribe: async function* ({ signal }) {
          await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
        },
      },
    },
  }
}

test("ambiguous entry pack emits one visible diagnostic per session", async () => {
  const previous = process.env.NEURON_LOOPER_PREFIX
  delete process.env.NEURON_LOOPER_PREFIX
  const root = mkdtempSync(join(tmpdir(), "looper-ws-"))
  for (const prefix of ["demo", "other"]) {
    const dir = join(root, ".vscode", "docs", prefix)
    mkdirSync(dir, { recursive: true })
    writeFileSync(join(dir, ".active-spec"), "spec.md\n")
  }
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const hook = fixture.hooks.get("context")
    const first = { sessionID: "ses_a", system: [], messages: [] }
    await hook(first)
    assert.match(JSON.stringify(first.messages), /ambiguous-prefix/)
    const second = { sessionID: "ses_a", system: [], messages: [] }
    await hook(second)
    assert.doesNotMatch(JSON.stringify(second.messages), /ambiguous-prefix/)
  } finally {
    await cleanup()
    if (previous === undefined) delete process.env.NEURON_LOOPER_PREFIX
    else process.env.NEURON_LOOPER_PREFIX = previous
  }
})

test("a spec locked by another session is reported once and never injected", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-ws-"))
  const dir = join(root, ".vscode", "docs", "demo")
  mkdirSync(join(dir, ".spec-locks"), { recursive: true })
  const spec = join(dir, "spec.md")
  writeFileSync(spec, "## ▶ 状态头\n- 状态: 施工中\n")
  writeFileSync(join(dir, ".active-spec"), "spec.md\n")
  writeFileSync(join(dir, ".spec-locks", "spec.json"), `${JSON.stringify({
    owner: "ses_other",
    specPath: spec,
    prefix: "demo",
    updatedAt: Date.now(),
    expiresAt: Date.now() + 60_000,
    pid: 1,
    host: "fixture",
  })}\n`)
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { sessionID: "ses_mine", id: "demo-looper-milestone" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const hook = fixture.hooks.get("context")
    const first = { sessionID: "ses_mine", system: [], messages: [] }
    await hook(first)
    assert.match(JSON.stringify(first.messages), /spec-locked/)
    assert.doesNotMatch(JSON.stringify(first.messages), /<entry-pack>/)
    const second = { sessionID: "ses_mine", system: [], messages: [] }
    await hook(second)
    assert.doesNotMatch(JSON.stringify(second.messages), /spec-locked/)
  } finally {
    await cleanup()
  }
})

test("session deletion releases the lock the session still holds", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-ws-"))
  const dir = join(root, ".vscode", "docs", "demo")
  mkdirSync(join(dir, ".spec-locks"), { recursive: true })
  const spec = join(dir, "spec.md")
  writeFileSync(spec, "## ▶ 状态头\n- 状态: 施工中\n")
  writeFileSync(join(dir, ".active-spec"), "spec.md\n")
  const lock = join(dir, ".spec-locks", "spec.json")
  writeFileSync(lock, `${JSON.stringify({
    owner: "ses_mine",
    specPath: spec,
    prefix: "demo",
    updatedAt: Date.now(),
    expiresAt: Date.now() + 60_000,
    pid: 1,
    host: "fixture",
  })}\n`)
  const fixture = createContext()
  let unblock
  let ready
  const gate = new Promise((resolve) => { unblock = resolve })
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.called", data: { sessionID: "ses_mine", name: "x" }, location: { directory: root } }
    ready()
    await gate
    yield { type: "session.deleted", data: { sessionID: "ses_mine" } }
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const event = { sessionID: "ses_mine", system: [], messages: [] }
    await fixture.hooks.get("context")(event)
    assert.ok(existsSync(lock))
    unblock()
    for (let index = 0; index < 50 && existsSync(lock); index += 1) {
      await new Promise((resolve) => setTimeout(resolve, 10))
    }
    assert.equal(existsSync(lock), false)
  } finally {
    await cleanup()
  }
})

test("plain session without looper docs stays silent", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-ws-"))
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.called", data: { sessionID: "ses_plain", name: "x" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const event = { sessionID: "ses_plain", system: [], messages: [] }
    await fixture.hooks.get("context")(event)
    assert.doesNotMatch(JSON.stringify(event.messages), /\[entry-pack\]/)
  } finally {
    await cleanup()
  }
})

test("entry pack injects the alignment every turn (full pack, then anchor)", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-align-"))
  const docs = join(root, ".vscode", "docs", "demo")
  mkdirSync(docs, { recursive: true })
  const spec = `## ▶ 状态头

- 状态: 施工中
- 阶段: engineering

## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user | confirmed |

## 做法

依据：Deadline
`
  writeFileSync(join(docs, "spec.md"), spec)
  writeFileSync(join(docs, ".active-spec"), "spec.md\n")
  const refs = join(root, ".vscode", "skills", "demo-looper-milestone", "references")
  mkdirSync(refs, { recursive: true })
  writeFileSync(join(refs, "demo.genome.md"), `| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user | confirmed | 约束 | 根 |  |`)
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const hook = fixture.hooks.get("context")
  const user = [{ role: "user", content: [{ type: "text", text: "@demo-looper-milestone go" }] }]
  const first = { sessionID: "ses_a", messages: [...user] }
  await hook(first)
  assert.match(JSON.stringify(first.messages), /Genome alignment: OK/)
  const second = { sessionID: "ses_a", messages: [...user] }
  await hook(second)
  assert.match(JSON.stringify(second.messages), /\[entry-anchor\]/)
  assert.match(JSON.stringify(second.messages), /Genome alignment: OK/)
  await cleanup()
})

test("looper session warns once when the entry pack cannot be built", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-ws-"))
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { sessionID: "ses_loop", id: "demo-looper-milestone" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const first = { sessionID: "ses_loop", system: [], messages: [] }
    await fixture.hooks.get("context")(first)
    assert.match(JSON.stringify(first.messages), /\[entry-pack\] docs-not-found/)
    const second = { sessionID: "ses_loop", system: [], messages: [] }
    await fixture.hooks.get("context")(second)
    assert.doesNotMatch(JSON.stringify(second.messages), /\[entry-pack\]/)
  } finally {
    await cleanup()
  }
})

test("session deletion drops recovery activation", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.input.started", data: { sessionID: "ses_a", name: "skill" } }
    yield { type: "session.tool.input.ended", data: { sessionID: "ses_a", text: '{"id":"neuron-looper-harness"}' } }
    yield { type: "session.deleted", data: { sessionID: "ses_a" } }
    yield { type: "session.compaction.ended", data: { sessionID: "ses_a" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const event = { sessionID: "ses_a", system: [], messages: [] }
  await fixture.hooks.get("context")(event)
  assert.doesNotMatch(JSON.stringify(event.messages), /上下文恢复/)
  await cleanup()
})

test("skill activation marks the loop and arms the 30-call checkpoint", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { sessionID: "ses_a", id: "demo-looper-milestone" } }
    for (let index = 0; index < 30; index += 1) {
      yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" } }
    }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const event = { sessionID: "ses_a", system: [], messages: [] }
  await fixture.hooks.get("context")(event)
  assert.match(JSON.stringify(event.messages), /checkpoint 30/)
  await cleanup()
})

for (const [label, event, where] of [
  ["without messages falls back to system", { sessionID: "ses_a", system: [] }, "system"],
  ["with neither messages nor system does not throw", { sessionID: "ses_a" }, null],
]) {
  test(`checkpoint injection ${label}`, async () => {
    const fixture = createContext()
    let ready
    const delivered = new Promise((resolve) => { ready = resolve })
    fixture.context.event.subscribe = async function* ({ signal }) {
      yield { type: "session.skill.activated", data: { sessionID: "ses_a", id: "demo-looper-milestone" } }
      for (let index = 0; index < 30; index += 1) {
        yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" } }
      }
      ready()
      await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
    }
    const cleanup = await plugin.setup(fixture.context)
    await delivered
    await fixture.hooks.get("context")(event)
    if (where) assert.match(JSON.stringify(event[where]), /checkpoint 30/)
    await cleanup()
  })
}

test("loop activation survives a plugin reload", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { sessionID: "ses_a", id: "demo-looper-milestone" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  let cleanup = await plugin.setup(fixture.context)
  await delivered
  await cleanup()

  let readyAgain
  const deliveredAgain = new Promise((resolve) => { readyAgain = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    for (let index = 0; index < 30; index += 1) {
      yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" } }
    }
    readyAgain()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  cleanup = await plugin.setup(fixture.context)
  await deliveredAgain
  const event = { sessionID: "ses_a", system: [], messages: [] }
  await fixture.hooks.get("context")(event)
  assert.match(JSON.stringify(event.messages), /checkpoint 30/)
  await cleanup()
})

test("plugin registers only the context hook", async () => {
  const fixture = createContext()
  const cleanup = await plugin.setup(fixture.context)
  assert.equal(plugin.id, "opencode-context")
  assert.deepEqual(fixture.commands, [])
  assert.deepEqual(fixture.tools, [])
  assert.ok(fixture.hooks.has("context"))
  await cleanup()
})

test("completed compaction injects one session-scoped recovery reminder", async () => {
  const fixture = createContext()
  let delivered
  const eventsDelivered = new Promise((resolve) => { delivered = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.input.started", data: { sessionID: "ses_a", name: "skill" } }
    yield { type: "session.tool.input.ended", data: { sessionID: "ses_a", text: '{"id":"demo-looper-milestone"}' } }
    yield { type: "session.compaction.failed", data: { sessionID: "ses_b" } }
    yield { type: "session.compaction.ended", data: { sessionID: "ses_a" } }
    delivered()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await eventsDelivered
  const hook = fixture.hooks.get("context")
  const first = { sessionID: "ses_a", system: [], messages: [] }
  await hook(first)
  assert.match(JSON.stringify(first.messages), /上下文恢复/)
  const second = { sessionID: "ses_a", system: [], messages: [] }
  await hook(second)
  assert.doesNotMatch(JSON.stringify(second.messages), /上下文恢复/)
  const other = { sessionID: "ses_b", system: [], messages: [] }
  await hook(other)
  assert.doesNotMatch(JSON.stringify(other.messages), /上下文恢复/)
  assert.deepEqual(first.system, [])
  await cleanup()
})

test("standalone harness and engineering get recovery without widening it to sibling skills", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    for (const [sessionID, id] of [["ses_h", "neuron-looper-harness"], ["ses_e", "neuron-looper-engineering"], ["ses_t", "neuron-looper-testify"]]) {
      yield { type: "session.tool.input.started", data: { sessionID, name: "skill" } }
      yield { type: "session.tool.input.ended", data: { sessionID, text: JSON.stringify({ id }) } }
      yield { type: "session.compaction.ended", data: { sessionID } }
    }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const hook = fixture.hooks.get("context")
  for (const [sessionID, expected] of [["ses_h", true], ["ses_e", true], ["ses_t", false]]) {
    const event = { sessionID, system: [], messages: [] }
    await hook(event)
    assert.equal(JSON.stringify(event.messages).includes("上下文恢复"), expected, sessionID)
  }
  await cleanup()
})

test("empty skill input stream resolves from the matching tool call ID", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.input.started", data: { sessionID: "ses_a", id: "call_skill", name: "skill" } }
    yield { type: "session.tool.input.ended", data: { sessionID: "ses_a", id: "call_skill", text: "" } }
    yield { type: "session.tool.called", data: { sessionID: "ses_a", id: "other", input: { id: "neuron-looper-harness" } } }
    yield { type: "session.tool.called", data: { sessionID: "ses_a", id: "call_skill", input: { id: "neuron-looper-harness" } } }
    yield { type: "session.compaction.ended", data: { sessionID: "ses_a" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const event = { sessionID: "ses_a", system: [], messages: [] }
  await fixture.hooks.get("context")(event)
  assert.match(JSON.stringify(event.messages), /上下文恢复/)
  await cleanup()
})

test("checkpoint is detected before the completed event reaches the subscriber", async () => {
  const fixture = createContext()
  let ready, release, delivered
  const active = new Promise((resolve) => { ready = resolve })
  const eventReleased = new Promise((resolve) => { release = resolve })
  const eventDelivered = new Promise((resolve) => { delivered = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.input.started", data: { sessionID: "ses_a", name: "skill" } }
    yield { type: "session.tool.input.ended", data: { sessionID: "ses_a", text: '{"id":"demo-looper-milestone"}' } }
    ready()
    await eventReleased
    yield { type: "session.compaction.ended", data: { sessionID: "ses_a", text: "Summary" } }
    delivered()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await active
  const hook = fixture.hooks.get("context")
  const checkpoint = { id: "msg_compact", role: "user", content: [{ type: "text", text: "<conversation-checkpoint>\n<summary>\nSummary\n</summary>\n</conversation-checkpoint>" }] }
  const first = { sessionID: "ses_a", system: [], messages: [checkpoint] }
  await hook(first)
  assert.match(JSON.stringify(first.messages), /上下文恢复/)
  release()
  await eventDelivered
  const second = { sessionID: "ses_a", system: [], messages: [checkpoint] }
  await hook(second)
  assert.doesNotMatch(JSON.stringify(second.messages), /上下文恢复/)
  await cleanup()
})

test("context hook appends a trailing message instead of touching the system prompt", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.input.started", data: { sessionID: "ses_a", name: "skill" } }
    yield { type: "session.tool.input.ended", data: { sessionID: "ses_a", text: '{"id":"demo-looper-milestone"}' } }
    yield { type: "session.compaction.ended", data: { sessionID: "ses_a" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  const hook = fixture.hooks.get("context")
  const event = { sessionID: "ses_a", system: [{ type: "text", text: "base" }], messages: [] }
  await hook(event)
  assert.deepEqual(event.system, [{ type: "text", text: "base" }])
  assert.equal(event.messages.length, 1)
  assert.equal(event.messages[0].role, "user")
  assert.match(event.messages[0].content[0].text, /上下文恢复/)
  await cleanup()
})

test("plugin cleanup awaits the event loop and clears session maps", async () => {
  const fixture = createContext()
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  let loopEnded = false
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { sessionID: "ses_a", id: "demo-looper-milestone" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
    await new Promise((resolve) => setTimeout(resolve, 30))
    loopEnded = true
  }
  const cleanup = await plugin.setup(fixture.context)
  await delivered
  await fixture.hooks.get("context")({ sessionID: "ses_a", system: [], messages: [] })
  const pending = cleanup()
  assert.equal(loopEnded, false)
  await pending
  assert.equal(loopEnded, true)
  const again = { sessionID: "ses_a", system: [], messages: [] }
  await fixture.hooks.get("context")(again)
  // packsInjected and milestone arming were cleared: a post-cleanup hook must not
  // still treat the session as already injected / still armed from the old life.
  assert.doesNotMatch(JSON.stringify(again.messages ?? []), /checkpoint /)
})

test("context hook hydrates looper:active once and skips repeat inspect after docs-not-found", async () => {
  const root = mkdtempSync(join(tmpdir(), "looper-plain-"))
  const fixture = createContext()
  fixture.context.diagnostics = { loadActive: 0, inspect: 0 }
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.tool.called", data: { sessionID: "ses_a", name: "x" }, location: { directory: root } }
    yield { type: "session.tool.called", data: { sessionID: "ses_b", name: "x" }, location: { directory: root } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    const hook = fixture.hooks.get("context")
    await hook({ sessionID: "ses_a", system: [], messages: [] })
    await hook({ sessionID: "ses_a", system: [], messages: [] })
    assert.equal(fixture.context.diagnostics.loadActive, 1)
    assert.equal(fixture.context.diagnostics.inspect, 1)
    await hook({ sessionID: "ses_b", system: [], messages: [] })
    assert.equal(fixture.context.diagnostics.loadActive, 2)
    assert.equal(fixture.context.diagnostics.inspect, 2)
  } finally {
    await cleanup()
  }
})

test("skill activation is one path, one save, and ignores a missing sessionID", async () => {
  const fixture = createContext()
  let sets = 0
  const innerSet = fixture.context.storage.set
  fixture.context.storage.set = async (key, value) => {
    if (String(key).startsWith("looper:active:")) sets += 1
    return innerSet(key, value)
  }
  let ready
  const delivered = new Promise((resolve) => { ready = resolve })
  fixture.context.event.subscribe = async function* ({ signal }) {
    yield { type: "session.skill.activated", data: { id: "demo-looper-milestone" } }
    yield { type: "session.skill.activated", data: { sessionID: "ses_both", id: "demo-looper-milestone neuron-looper-harness" } }
    ready()
    await new Promise((resolve) => signal.addEventListener("abort", resolve, { once: true }))
  }
  const cleanup = await plugin.setup(fixture.context)
  try {
    await delivered
    assert.equal(sets, 1)
    assert.equal(fixture.storage.has("looper:active:undefined"), false)
    const saved = fixture.storage.get("looper:active:ses_both")
    assert.equal(saved?.milestone, true)
    assert.equal(saved?.recovery, true)
  } finally {
    await cleanup()
  }
})
