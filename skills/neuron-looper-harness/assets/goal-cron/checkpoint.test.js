import test from "node:test"
import assert from "node:assert/strict"
import {
  CHECKPOINT_QUESTIONS,
  DEFAULT_CHECKPOINT_EVERY,
  checkpointDecision,
  checkpointText,
  compactionRecoveryText,
  createCompactionRecovery,
  looksLikeMilestone,
  looksLikeRecoverySkill,
  createCheckpoint,
  parseCheckpointEvery,
} from "./checkpoint.js"

test("compaction recovery is session-scoped, success-only and consumed once", () => {
  const recovery = createCompactionRecovery()
  recovery.note("session.compaction.failed", "ses_a", true)
  recovery.note("session.compaction.ended", "ses_b", false)
  assert.equal(recovery.take("ses_a"), false)
  assert.equal(recovery.take("ses_b"), false)
  recovery.note("session.compaction.ended", "ses_a", true)
  assert.equal(recovery.take("ses_b"), false)
  assert.equal(recovery.take("ses_a"), true)
  assert.equal(recovery.take("ses_a"), false)
  recovery.note("session.compaction.ended", "ses_a", true)
  recovery.reset()
  assert.equal(recovery.take("ses_a"), false)
  assert.match(compactionRecoveryText(), /未验证项/)
})

test("checkpoint in the request closes the completed-event race without duplicate reminders", () => {
  const recovery = createCompactionRecovery()
  const messages = [{ id: "msg_checkpoint", role: "user", content: [{ type: "text", text: "<conversation-checkpoint>\n<summary>\nSummary\n</summary>\n</conversation-checkpoint>" }] }]
  recovery.observe("ses_a", messages, false)
  assert.equal(recovery.take("ses_a"), false)
  recovery.observe("ses_a", messages, true)
  assert.equal(recovery.take("ses_a"), true)
  recovery.note("session.compaction.ended", "ses_a", true, "Summary\n")
  recovery.observe("ses_a", messages, true)
  assert.equal(recovery.take("ses_a"), false)
  recovery.observe("ses_b", messages, true)
  assert.equal(recovery.take("ses_b"), true)
  const next = [{ ...messages[0], id: "msg_next" }]
  recovery.note("session.compaction.ended", "ses_a", true, "Summary")
  recovery.observe("ses_a", next, true)
  assert.equal(recovery.take("ses_a"), true)
  assert.equal(recovery.take("ses_a"), false)
})

test("native checkpoint triggers before its event and does not repeat, including mixed checkpoints", () => {
  const recovery = createCompactionRecovery()
  const native = [{ role: "assistant", content: [{ type: "compaction", provider: "fake", id: "cmp_test", encrypted: "opaque" }] }]
  const summary = [{ id: "msg_summary", role: "user", content: [{ type: "text", text: "<conversation-checkpoint>\n<summary>\nSummary\n</summary>\n</conversation-checkpoint>" }] }]
  recovery.observe("ses_a", [...summary, ...native], true)
  assert.equal(recovery.take("ses_a"), true)
  recovery.note("session.compaction.ended", "ses_a", true, "", native)
  recovery.observe("ses_a", [...summary, ...native], true)
  assert.equal(recovery.take("ses_a"), false)
  recovery.note("session.compaction.ended", "ses_b", true, "", native)
  recovery.observe("ses_b", native, true)
  assert.equal(recovery.take("ses_b"), true)
  assert.equal(recovery.take("ses_b"), false)
})

test("duplicate ended events and a second compaction neither double-fire nor get missed", () => {
  const recovery = createCompactionRecovery()
  recovery.note("session.compaction.ended", "ses_a", true, "one")
  assert.equal(recovery.take("ses_a"), true)
  recovery.note("session.compaction.ended", "ses_a", true, "one")
  assert.equal(recovery.take("ses_a"), false)
  const checkpoint = (id, text) => ({ id, role: "user", content: [{ type: "text", text: `<conversation-checkpoint>\n<summary>\n${text}\n</summary>\n</conversation-checkpoint>` }] })
  const oldCheckpoint = checkpoint("m1", "one")
  const newCheckpoint = checkpoint("m2", "two")
  recovery.observe("ses_a", [oldCheckpoint], true)
  assert.equal(recovery.take("ses_a"), true)
  recovery.observe("ses_a", [oldCheckpoint, newCheckpoint], true)
  assert.equal(recovery.take("ses_a"), true)
  const native = (id) => ({ role: "assistant", content: [{ type: "compaction", provider: "fake", id, encrypted: "opaque" }] })
  const second = createCompactionRecovery()
  second.observe("ses_a", [native("c1")], true)
  assert.equal(second.take("ses_a"), true)
  second.observe("ses_a", [native("c1"), native("c2")], true)
  assert.equal(second.take("ses_a"), true)
})

test("milestone and recovery detection reject -extra suffixes and non-id JSON mentions", () => {
  assert.ok(!looksLikeMilestone("neuron-looper-milestone-extra"))
  assert.ok(looksLikeMilestone("neuron-looper-milestone"))
  assert.ok(looksLikeRecoverySkill('{"id":"neuron-looper-harness"}'))
  assert.ok(looksLikeRecoverySkill('{"id":"neuron-looper-engineering"}'))
  assert.ok(!looksLikeRecoverySkill('{"id":"neuron-looper-harness-extra"}'))
  assert.ok(!looksLikeRecoverySkill('{"id":"other","note":"see neuron-looper-harness"}'))
})

test("parseCheckpointEvery defaults, disables, and rejects nonsense", () => {
  assert.equal(parseCheckpointEvery({}), DEFAULT_CHECKPOINT_EVERY)
  assert.equal(parseCheckpointEvery({ NEURON_LOOPER_CHECKPOINT_EVERY: "" }), DEFAULT_CHECKPOINT_EVERY)
  assert.equal(parseCheckpointEvery({ NEURON_LOOPER_CHECKPOINT_EVERY: "7" }), 7)
  assert.equal(parseCheckpointEvery({ NEURON_LOOPER_CHECKPOINT_EVERY: "0" }), 0)
  assert.equal(parseCheckpointEvery({ NEURON_LOOPER_CHECKPOINT_EVERY: "-3" }), 0)
  assert.equal(parseCheckpointEvery({ NEURON_LOOPER_CHECKPOINT_EVERY: "abc" }), DEFAULT_CHECKPOINT_EVERY)
})

test("the counter arms exactly on the Nth tool call, per session", () => {
  const counter = createCheckpoint({ every: 3 })
  counter.noteToolCall("ses_a")
  counter.noteToolCall("ses_a")
  assert.equal(counter.peek("ses_a"), null)
  counter.noteToolCall("ses_a")
  assert.equal(counter.peek("ses_a"), 3)
  counter.noteToolCall("ses_b")
  assert.equal(counter.peek("ses_b"), null)
  assert.equal(counter.count("ses_b"), 1)
  counter.noteToolCall("ses_a")
  assert.equal(counter.peek("ses_a"), 3)
  counter.noteToolCall("ses_a")
  counter.noteToolCall("ses_a")
  assert.equal(counter.peek("ses_a"), 6)
})

test("peek does not consume; take consumes exactly once", () => {
  const counter = createCheckpoint({ every: 2 })
  counter.noteToolCall("ses_a")
  counter.noteToolCall("ses_a")
  assert.equal(counter.peek("ses_a"), 2)
  assert.equal(counter.peek("ses_a"), 2)
  assert.equal(counter.take("ses_a"), 2)
  assert.equal(counter.take("ses_a"), null)
})

test("every <= 0 disables counting entirely", () => {
  const counter = createCheckpoint({ every: 0 })
  for (let i = 0; i < 100; i += 1) counter.noteToolCall("ses_a")
  assert.equal(counter.count("ses_a"), 0)
  assert.equal(counter.peek("ses_a"), null)
})

test("reset clears one session or all of them", () => {
  const counter = createCheckpoint({ every: 1 })
  counter.noteToolCall("ses_a")
  counter.noteToolCall("ses_b")
  assert.equal(counter.peek("ses_a"), 1)
  counter.reset("ses_a")
  assert.equal(counter.peek("ses_a"), null)
  assert.equal(counter.peek("ses_b"), 1)
  counter.reset()
  assert.equal(counter.peek("ses_b"), null)
})

test("checkpointText names the three questions and the next-step choices", () => {
  const text = checkpointText(30, 30)
  assert.match(text, /\[checkpoint 30\]/)
  for (const question of CHECKPOINT_QUESTIONS) assert.ok(text.includes(question), question)
  assert.match(text, /继续 \/ 换路 \/ 停下问用户/)
})

test("scope gate: no checkpoint without a milestone invocation", () => {
  const construction = /施工中/
  assert.equal(checkpointDecision({ armed: 30, active: false, scope: "milestone", status: "施工中", construction }), "drop")
  assert.equal(checkpointDecision({ armed: 30, active: true, scope: "milestone", status: "施工中", construction }), "inject")
  assert.equal(checkpointDecision({ armed: 30, active: false, scope: "always", status: "施工中", construction }), "inject")
  assert.equal(checkpointDecision({ armed: 30, active: true, scope: "milestone", status: "讨论中", construction }), "drop")
  assert.equal(checkpointDecision({ armed: 30, active: true, scope: "milestone", status: null, construction }), "inject")
  assert.equal(checkpointDecision({ armed: null, active: true, scope: "milestone", status: "施工中", construction }), "none")
})

test("milestone detection matches the skill name, not a sibling skill", () => {
  assert.ok(looksLikeMilestone("neuron-looper-milestone"))
  assert.ok(looksLikeMilestone('{"name":"acme-looper-milestone"}'))
  assert.ok(!looksLikeMilestone("neuron-looper-initialize"))
  assert.ok(!looksLikeMilestone(""))
})

test("recovery includes standalone harness and engineering without enabling unrelated skills", () => {
  assert.ok(looksLikeRecoverySkill('{"id":"neuron-looper-harness"}'))
  assert.ok(looksLikeRecoverySkill('{"id":"neuron-looper-engineering"}'))
  assert.ok(looksLikeRecoverySkill('{"id":"demo-looper-milestone"}'))
  assert.ok(!looksLikeRecoverySkill('{"id":"neuron-looper-harness-extra"}'))
  assert.ok(!looksLikeRecoverySkill('{"id":"neuron-looper-testify"}'))
  assert.ok(!looksLikeMilestone("neuron-looper-harness"))
})
