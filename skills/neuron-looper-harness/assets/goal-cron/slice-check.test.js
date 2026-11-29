import test from "node:test"
import assert from "node:assert/strict"
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import plugin from "./index.js"
import { findGateScript, runSliceGate, sliceRefusal } from "./slice-check.js"

// The installed copy sits outside the skills tree, so the real gate may be unreachable there;
// those cases then skip (the canonical source run covers them) instead of failing the install.
const GATE = findGateScript(join(tmpdir(), "slice-gate-probe", "spec.md"))
const REAL = { skip: GATE ? false : "gate.py not reachable from this copy" }

const MISSING = "## S1 记录\nunit tests green; next S2\n"
const COMPLETE = "## S1 记录\nreceipt testify✓ smoke✓\n评审：`runs/s1/review.md`\n已完成 2/3 ≈ 67%（剩 1 项）· 下一步 S2\n"

function workspace(text) {
  const root = mkdtempSync(join(tmpdir(), "slice-gate-"))
  const docs = join(root, ".vscode", "docs", "demo")
  mkdirSync(docs, { recursive: true })
  writeFileSync(join(docs, "spec.md"), text)
  writeFileSync(join(docs, ".active-spec"), "spec.md\n")
  return { root, spec: join(docs, "spec.md") }
}

test("runSliceGate skips silently when the gate is unavailable or unparsable", () => {
  assert.equal(runSliceGate("", { script: "/x/gate.py" }), null)
  assert.equal(runSliceGate("/x/spec.md", { script: null }), null)
  assert.equal(runSliceGate("/x/spec.md", { script: "g", run: () => ({ error: new Error("ENOENT") }) }), null)
  assert.equal(runSliceGate("/x/spec.md", { script: "g", run: () => ({ status: 2, stdout: "nope" }) }), null)
  assert.equal(runSliceGate("/x/spec.md", { script: "g", run: () => ({ status: 2, stdout: '{"found":false}' }) }), null)
})

test("runSliceGate reports a found slice record with missing items", () => {
  const stdout = JSON.stringify({ found: true, slice: "S2 记录", missing: ["remaining"], errors: ["slice [S2 记录]: missing remaining"], format: "/h/status-report.md" })
  const result = runSliceGate("/x/spec.md", { script: "g", run: () => ({ status: 2, stdout }) })
  assert.deepEqual(result.missing, ["remaining"])
  const text = sliceRefusal("goal_complete", result)
  assert.match(text, /goal_complete 已拒绝/)
  assert.match(text, /已完成 x\/y≈p%/)
  assert.match(text, /格式见: \/h\/status-report.md/)
})

test("real gate script: missing items block, complete record passes", REAL, () => {
  const bad = workspace(MISSING)
  assert.ok(findGateScript(bad.spec))
  assert.deepEqual(runSliceGate(bad.spec)?.missing, ["testify", "review", "remaining"])
  assert.equal(runSliceGate(workspace(COMPLETE).spec), null)
})

test("real gate script: legacy 剩余 form still passes", REAL, () => {
  assert.equal(runSliceGate(workspace(COMPLETE.replace("已完成 2/3 ≈ 67%（剩 1 项）", "剩余 1/3 ≈ 33%")).spec), null)
})

test("real gate script: a done share that disagrees with x/y blocks", REAL, () => {
  assert.deepEqual(runSliceGate(workspace(COMPLETE.replace("≈ 67%", "≈ 33%")).spec)?.missing, ["pct"])
})

async function setup(text, sliceGate) {
  const { root } = workspace(text)
  const tools = []
  const storage = new Map()
  const registration = () => ({ dispose: async () => {} })
  const context = {
    directory: root,
    sliceGate,
    command: { transform: async (cb) => { cb({ add: () => {} }); return registration() } },
    tool: { transform: async (cb) => { cb({ add: (t) => tools.push(t) }); return registration() } },
    session: { hook: async () => registration(), prompt: async () => {}, synthetic: async () => {}, interrupt: async () => {} },
    skill: { list: async () => [] },
    storage: {
      get: async (k) => storage.get(k), set: async (k, v) => storage.set(k, v), remove: async (k) => storage.delete(k),
      scan: async ({ prefix }) => ({ entries: [...storage.entries()].filter(([k]) => k.startsWith(prefix)).map(([key, value]) => ({ key, value })) }),
    },
    event: { subscribe: async function* ({ signal }) { await new Promise((r) => signal.addEventListener("abort", r, { once: true })) } },
  }
  const cleanup = await plugin.setup(context)
  storage.set("goal/ses_s", { sessionID: "ses_s", goal: "g", status: "active", round: 1, maxRounds: 20, server: "x" })
  const tool = (name) => tools.find((t) => t.name === name)
  return { storage, tool, cleanup }
}

test("goal_complete refuses while the slice record misses exit evidence", REAL, async () => {
  const f = await setup(MISSING)
  const out = await f.tool("goal_complete").execute({ summary: "s", evidence: "e" }, { sessionID: "ses_s" })
  assert.match(out.content, /goal_complete 已拒绝/)
  assert.ok(f.storage.has("goal/ses_s"))
  await f.cleanup()
})

test("goal_complete proceeds when the slice record is complete", REAL, async () => {
  const f = await setup(COMPLETE)
  const out = await f.tool("goal_complete").execute({ summary: "s", evidence: "e" }, { sessionID: "ses_s" })
  assert.match(out.content, /goal 已完成/)
  assert.ok(!f.storage.has("goal/ses_s"))
  await f.cleanup()
})

test("goal_pause refuses on missing evidence unless slice_unfinished", REAL, async () => {
  const f = await setup(MISSING)
  const refused = await f.tool("goal_pause").execute({ reason: "r" }, { sessionID: "ses_s" })
  assert.match(refused.content, /goal_pause 已拒绝.*\n[\s\S]*slice_unfinished=true/)
  assert.equal(f.storage.get("goal/ses_s").status, "active")
  await f.tool("goal_pause").execute({ reason: "r", slice_unfinished: true }, { sessionID: "ses_s" })
  assert.equal(f.storage.get("goal/ses_s").status, "paused")
  await f.cleanup()
})

test("no resolvable spec skips the gate silently", async () => {
  const f = await setup(MISSING, () => { throw new Error("boom") })
  const out = await f.tool("goal_complete").execute({ summary: "s", evidence: "e" }, { sessionID: "ses_s" })
  assert.match(out.content, /goal 已完成/)
  await f.cleanup()
})
