import test from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { existsSync, mkdtempSync, mkdirSync, readFileSync, rmSync, statSync, unlinkSync, utimesSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { delimiter, dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import {
  ENTRY_SECTIONS,
  buildEntryPack,
  createEntryPack,
  findDocsDir,
  listPointers,
  mentionPrefix,
  readPointer,
  skillRoots,
  sliceSection,
  stageMarker,
  specStatus,
} from "./entry-pack.js"

test("stage marker is read only from the state head and rejects ambiguity", () => {
  assert.equal(stageMarker("## ▶ 状态头\n| 阶段规则 | build |\n"), "engineering")
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段规则: gates\n"), "gates")
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段: brainstorming\n"), null)
  assert.equal(stageMarker("## ▶ 状态头\n| 阶段 | engineering |\n"), "engineering")
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段: testify\n"), "testify")
  assert.equal(stageMarker("## ▶ 状态头\n| 阶段 | **engineering** |\n"), "engineering")
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段: entry\n"), "spec")
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段: engineering\n- 阶段规则: build\n"), null)
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段: 施工中\n"), null)
  assert.equal(stageMarker("## ▶ 状态头\n- 状态: 施工中\n## 其他\n- 阶段规则: build\n"), null)
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段规则: build\n- 阶段规则: ship\n"), null)
  assert.equal(stageMarker("## ▶ 状态头\n- 阶段规则: ../../other\n"), null)
})

test("phase marker renders the v79 next-artifact line", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段: testify"))
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).stage, "testify")
  assert.equal(pack.inspect(fixture.root).nextArtifact, "Skill(testify) 坐标 + 测试计划卡 + 证据档 + 冒烟 / 回归记录")
  assert.match(pack.render(fixture.root), /阶段: testify · 下一产物:/)
})

test("entry pack hints only an existing stage reference for the selected project", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: build"))
  const refs = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references")
  mkdirSync(refs, { recursive: true })
  const reference = join(refs, "build.md")
  writeFileSync(reference, "stage reference content must not be injected")
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).stage, "engineering")
  assert.equal(pack.inspect(fixture.root).stageReference, reference)
  assert.ok(pack.render(fixture.root).includes(reference))
  assert.match(pack.render(fixture.root), /阶段: engineering · 下一产物:/)
  assert.doesNotMatch(pack.render(fixture.root), /stage reference content/)
  writeFileSync(fixture.spec, SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: gates"))
  pack.reset()
  assert.equal(pack.inspect(fixture.root).stageReference, null)
  assert.doesNotMatch(pack.render(fixture.root), /gates\.md/)
})

test("a thin instance (v71) falls back to the shared neuron-looper-core reference", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: gates"))
  const core = join(fixture.root, ".vscode", "skills", "neuron-looper-core", "references")
  mkdirSync(core, { recursive: true })
  const reference = join(core, "gates.md")
  writeFileSync(reference, "core gate rules")
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).stageReference, reference)
  const inst = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references")
  mkdirSync(inst, { recursive: true })
  writeFileSync(join(inst, "gates.md"), "instance gate rules")
  pack.reset()
  assert.equal(pack.inspect(fixture.root).stageReference, join(inst, "gates.md"))
})

test("a changed explicit stage selects the new reference after cache refresh", () => {
  let now = 0
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: build"))
  const refs = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references")
  mkdirSync(refs, { recursive: true })
  writeFileSync(join(refs, "build.md"), "build rules")
  writeFileSync(join(refs, "gates.md"), "gate rules")
  const pack = createEntryPack({ env: {}, now: () => now })
  assert.match(pack.render(fixture.root), /build\.md/)
  writeFileSync(fixture.spec, SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: gates"))
  utimesSync(fixture.spec, new Date(), new Date(Date.now() + 5_000))
  now = 3001
  assert.match(pack.render(fixture.root), /gates\.md/)
  assert.doesNotMatch(pack.render(fixture.root), /build\.md/)
})

test("cache refresh notices a stage reference appearing or disappearing", () => {
  let now = 0
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: build"))
  const refs = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references")
  mkdirSync(refs, { recursive: true })
  const reference = join(refs, "build.md")
  const pack = createEntryPack({ env: {}, now: () => now })
  assert.equal(pack.inspect(fixture.root).stageReference, null)
  writeFileSync(reference, "build rules")
  now = 3001
  assert.equal(pack.inspect(fixture.root).stageReference, reference)
  unlinkSync(reference)
  now = 6002
  assert.equal(pack.inspect(fixture.root).stageReference, null)
})

const SPEC = `# 在办 spec

## ▶ 状态头

- 状态: 施工中
- 当前切片: B 线查表

## ▶ 当前切片卡

| 项 | 值 |
|---|---|
| 目标 | replace the lookup depth |

## ⏳ 待你决定

- 是否回滚 A 臂

## 切片 1

历史正文, 不该被注入。
`

test("testify phase maps to the testify skill", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段: testify"))
  const skill = join(fixture.root, ".vscode", "skills", "neuron-looper-testify", "SKILL.md")
  mkdirSync(dirname(skill), { recursive: true })
  writeFileSync(skill, "testify rules")
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).stageReference, skill)
  assert.match(pack.render(fixture.root), /neuron-looper-testify\/SKILL\.md/)
})

const GENOME = `| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user:test | confirmed | 约束 | 根 |  |`

const ALIGNED_SPEC = SPEC.replace("## 切片 1", `## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user:test | confirmed |

## 做法

依据：Deadline

## 切片 1`)

test("entry pack injects the genome-alignment verdict", () => {
  const fixture = workspace(ALIGNED_SPEC)
  const genome = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references", "demo.genome.md")
  mkdirSync(dirname(genome), { recursive: true })
  writeFileSync(genome, GENOME)
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).alignment.status, "OK")
  const rendered = pack.render(fixture.root)
  assert.match(rendered, /Genome alignment: OK \(1 rows\)/)
  assert.ok(rendered.includes(genome))
})

test("entry pack reports drift from the genome", () => {
  const fixture = workspace(ALIGNED_SPEC.replace("Fail after the limit.", "Fail immediately."))
  const genome = join(fixture.root, ".vscode", "skills", "demo-looper-milestone", "references", "demo.genome.md")
  mkdirSync(dirname(genome), { recursive: true })
  writeFileSync(genome, GENOME)
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).alignment.status, "DRIFT")
  assert.match(pack.render(fixture.root), /Genome alignment: DRIFT \(1\)/)
})

function workspace(specText = SPEC) {
  const root = mkdtempSync(join(tmpdir(), "entry-pack-"))
  const docsRoot = join(root, ".vscode", "docs")
  const prefixDir = join(docsRoot, "demo")
  mkdirSync(prefixDir, { recursive: true })
  const spec = join(prefixDir, "spec-a.md")
  writeFileSync(spec, specText)
  writeFileSync(join(prefixDir, ".active-spec"), "spec-a.md\n")
  return { root, docsRoot, prefixDir, spec, dir: join(root, "sub", "dir") }
}

function writeLock(fixture, name, lock) {
  const dir = join(fixture.prefixDir, ".spec-locks")
  mkdirSync(dir, { recursive: true })
  const file = join(dir, `${name}.json`)
  writeFileSync(file, `${JSON.stringify({ prefix: "demo", pid: 4242, host: "fixture", ...lock })}\n`)
  return file
}

test("sliceSection returns one section and stops at the next heading", () => {
  const head = sliceSection(SPEC, "## ▶ 状态头")
  assert.match(head, /状态: 施工中/)
  assert.doesNotMatch(head, /切片卡/)
})

test("sliceSection returns null for a missing or empty section", () => {
  assert.equal(sliceSection(SPEC, "## ▶ 不存在"), null)
  assert.equal(sliceSection("## ▶ 状态头\n\n## 下一节\n", "## ▶ 状态头"), null)
})

test("sliceSection ignores prose and fenced templates before the real heading", () => {
  const prose = "# spec\n\n本 spec 的 ## ▶ 状态头 在下面。\n\n## 其他\nx\n\n## ▶ 状态头\nreal\n"
  assert.match(sliceSection(prose, "## ▶ 状态头"), /real/)
  const fenced = "# spec\n\n```md\n## ▶ 状态头\nfake\n```\n\n## ▶ 状态头\nreal\n"
  assert.match(sliceSection(fenced, "## ▶ 状态头"), /real/)
  assert.doesNotMatch(sliceSection(fenced, "## ▶ 状态头"), /fake/)
})

test("specStatus is scoped to the state head when it exists", () => {
  assert.equal(specStatus("- 状态: 已收口\n\n## ▶ 状态头\n| 状态 | 施工中 |\n"), "施工中")
})

test("buildEntryPack keeps the three control blocks and drops history", () => {
  const pack = buildEntryPack(SPEC)
  assert.match(pack, /<entry-pack>/)
  assert.match(pack, /状态: 施工中/)
  assert.match(pack, /replace the lookup depth/)
  assert.match(pack, /是否回滚 A 臂/)
  assert.doesNotMatch(pack, /历史正文/)
  assert.equal(buildEntryPack("没有控制块的 spec"), null)
})

test("buildEntryPack clips to the byte budget with a visible marker", () => {
  const long = `## ▶ 当前切片卡\n\n${"长".repeat(5000)}\n`
  const pack = buildEntryPack(long, { maxBytes: 1200 })
  assert.ok(Buffer.byteLength(pack, "utf8") < 1300)
  assert.match(pack, /已截断/)
})

test("water-filling keeps a long slice card when the other blocks are short", () => {
  const text = `## ▶ 状态头\n${"状".repeat(300)}\n\n## ▶ 当前切片卡\n${"卡".repeat(1158)}\n\n## ⏳ 待你决定\n${"决".repeat(90)}\n`
  const pack = buildEntryPack(text, { maxBytes: 6144 })
  assert.ok(Buffer.byteLength(pack, "utf8") <= 6144)
  assert.doesNotMatch(pack, /已截断/)
})

test("a long status head cannot hide the other control blocks", () => {
  const text = SPEC.replace("- 当前切片: B 线查表", `- 当前切片: ${"长".repeat(5000)}`)
  const pack = buildEntryPack(text, { maxBytes: 1200, specPath: "/workspace/spec.md" })
  assert.ok(Buffer.byteLength(pack, "utf8") <= 1200)
  assert.match(pack, /状态: 施工中/)
  assert.match(pack, /replace the lookup depth/)
  assert.match(pack, /是否回滚 A 臂/)
  assert.match(pack, /状态头.*已截断/)
  assert.match(pack, /\/workspace\/spec.md/)
})

test("long control blocks are independently marked and keep valid Unicode within budget", () => {
  const text = ENTRY_SECTIONS.map((heading) => `${heading}\n${"🧭内容".repeat(2000)}`).join("\n\n")
  const pack = buildEntryPack(text, { maxBytes: 1200 })
  assert.ok(Buffer.byteLength(pack, "utf8") <= 1200)
  assert.equal((pack.match(/已截断/g) || []).length, 3)
  assert.doesNotMatch(pack, /\uFFFD/)
  for (const heading of ENTRY_SECTIONS) assert.ok(pack.includes(heading))
  assert.equal(buildEntryPack(text, { maxBytes: 64 }), null)
})

test("specStatus reads both the bullet and the table form", () => {
  assert.equal(specStatus(SPEC), "施工中")
  assert.equal(specStatus("| 状态 | 讨论中 |\n"), "讨论中")
  assert.equal(specStatus("无状态头"), null)
})

test("findDocsDir walks up to the workspace and gives up otherwise", () => {
  const fixture = workspace()
  assert.equal(findDocsDir(fixture.dir), fixture.docsRoot)
  assert.equal(findDocsDir(tmpdir()), null)
})

test("listPointers sorts newest first and ignores non-directories", () => {
  const fixture = workspace()
  const other = join(fixture.root, ".vscode", "docs", "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, ".active-spec"), "spec-b.md\n")
  utimesSync(join(other, ".active-spec"), new Date(Date.now() + 60_000), new Date(Date.now() + 60_000))
  const pointers = listPointers(fixture.docsRoot)
  assert.equal(pointers.length, 2)
  assert.equal(pointers[0].prefix, "other")
})

test("readPointer resolves absolute and workspace-relative pointers", () => {
  const fixture = workspace()
  assert.equal(readPointer(join(fixture.prefixDir, ".active-spec"), fixture.root), fixture.spec)
  writeFileSync(join(fixture.prefixDir, ".active-spec"), `"${fixture.spec}"\n`)
  assert.equal(readPointer(join(fixture.prefixDir, ".active-spec"), fixture.root), fixture.spec)
  assert.equal(readPointer(join(fixture.prefixDir, "missing"), fixture.root), null)
})

test("createEntryPack renders, reports status, and re-reads on change", () => {
  const fixture = workspace()
  const pack = createEntryPack({ env: {}, now: () => Date.now() })
  const first = pack.render(join(fixture.root, "sub", "dir"))
  assert.match(first, /当前切片卡/)
  assert.equal(pack.status(join(fixture.root, "sub", "dir")), "施工中")

  writeFileSync(fixture.spec, SPEC.replace("施工中", "讨论中").replace("replace the lookup depth", "换了个目标"))
  utimesSync(fixture.spec, new Date(), new Date(Date.now() + 5_000))
  pack.reset()
  assert.match(pack.render(join(fixture.root, "sub", "dir")), /换了个目标/)
  assert.equal(pack.status(join(fixture.root, "sub", "dir")), "讨论中")
})

test("createEntryPack honours NEURON_LOOPER_PREFIX and degrades without a pointer", () => {
  const fixture = workspace()
  const other = join(fixture.root, ".vscode", "docs", "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, ".active-spec"), "spec-b.md\n")
  const scoped = createEntryPack({ env: { NEURON_LOOPER_PREFIX: "demo" } })
  assert.match(scoped.render(join(fixture.root, "sub")), /当前切片卡/)
  const none = createEntryPack({ env: {} })
  assert.equal(none.render(tmpdir()), null)
  assert.equal(none.render(null), null)
})

test("diagnostics list candidates for an ambiguous pointer and readPointer rejects a directory", () => {
  const fixture = workspace()
  const other = join(fixture.docsRoot, "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, ".active-spec"), "missing.md\n")
  const result = createEntryPack({ env: {} }).inspect(fixture.root)
  assert.equal(result.reason, "ambiguous-prefix")
  assert.deepEqual(result.candidates.sort(), ["demo", "other"])
  const dir = join(fixture.root, "spec-dir")
  mkdirSync(dir)
  writeFileSync(join(fixture.root, ".pointer"), "spec-dir\n")
  assert.equal(readPointer(join(fixture.root, ".pointer"), fixture.root), null)
})

test("stage hint names the stage and warns when its reference is missing", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: build"))
  const rendered = createEntryPack({ env: {} }).render(fixture.root)
  assert.match(rendered, /阶段: engineering/)
  assert.match(rendered, /reference 未找到/)
})

test("a pinned prefix without a pointer never falls back to another project", () => {
  const fixture = workspace()
  const other = join(fixture.root, ".vscode", "docs", "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, ".active-spec"), "spec-b.md\n")
  const pinned = createEntryPack({ env: { NEURON_LOOPER_PREFIX: "absent" } })
  assert.equal(pinned.render(join(fixture.root, "sub")), null)
  writeFileSync(join(fixture.docsRoot, ".active-prefix"), "demo\n")
  assert.equal(pinned.render(join(fixture.root, "demo")), null)
  assert.equal(pinned.render(fixture.root), null)
})

test("the session's own subdirectory selects that project; a root session needs a lone pointer", () => {
  const fixture = workspace()
  const other = join(fixture.root, ".vscode", "docs", "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, "spec-b.md"), "## ▶ 当前切片卡\n\n另一项目的卡\n")
  writeFileSync(join(other, ".active-spec"), "spec-b.md\n")
  const pack = createEntryPack({ env: {} })
  // sub/dir belongs to no project directory and two pointers exist -> ambiguous, inject nothing
  assert.equal(pack.render(join(fixture.root, "sub", "dir")), null)
  // a session opened at <workspace>/demo selects the demo project
  assert.match(pack.render(join(fixture.root, "demo")), /replace the lookup depth/)
  // the workspace root with two pointers stays ambiguous on purpose
  assert.equal(pack.render(fixture.root), null)
  // a default pointer is not a cross-domain tie-breaker
  writeFileSync(join(fixture.docsRoot, ".active-prefix"), "demo\n")
  assert.equal(createEntryPack({ env: {} }).render(fixture.root), null)
  // an explicit mention still selects the project
  assert.match(createEntryPack({ env: {} }).render(fixture.root, "demo"), /replace the lookup depth/)
})

test("a milestone mention picks its project over the workspace default", () => {
  const fixture = workspace()
  const other = join(fixture.docsRoot, "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, "spec-b.md"), "## ▶ 当前切片卡\n\n另一项目的卡\n")
  writeFileSync(join(other, ".active-spec"), "spec-b.md\n")
  writeFileSync(join(fixture.docsRoot, ".active-prefix"), "other\n")
  const pack = createEntryPack({ env: {} })
  // a multi-pointer workspace ignores the default: no mention -> no pack
  assert.equal(pack.render(fixture.root), null)
  // @demo selects the project; the mention is part of the cache key
  assert.match(pack.render(fixture.root, "demo"), /replace the lookup depth/)
  // env pin still wins
  const pinned = createEntryPack({ env: { NEURON_LOOPER_PREFIX: "other" } })
  assert.match(pinned.render(fixture.root, "demo"), /另一项目的卡/)
  // an unknown mention does not fall back to another project's default
  assert.equal(pack.render(fixture.root, "absent"), null)
})

test("a session's own live lock selects its spec even after the pointer moves", () => {
  const fixture = workspace()
  const locked = join(fixture.prefixDir, "spec-b.md")
  writeFileSync(locked, SPEC.replace("replace the lookup depth", "锁定的目标"))
  const now = 10_000
  const file = writeLock(fixture, "spec-b", { owner: "ses_1", specPath: locked, updatedAt: now, expiresAt: now + 60_000 })
  const pack = createEntryPack({ env: {}, now: () => now })
  assert.match(pack.render(fixture.root, "", "ses_1"), /锁定的目标/)
  assert.doesNotMatch(pack.render(fixture.root, "", "ses_1"), /replace the lookup depth/)
  // another session without a lock still follows the pointer
  assert.match(pack.render(fixture.root, "", "ses_2"), /replace the lookup depth/)
  assert.equal(pack.inspect(fixture.root, "", "ses_1").lockSource, file)
})

test("another session's live lock blocks injection and is reported", () => {
  const fixture = workspace()
  const now = 20_000
  const file = writeLock(fixture, "spec-a", { owner: "ses_2", specPath: fixture.spec, updatedAt: now, expiresAt: now + 60_000 })
  const pack = createEntryPack({ env: {}, now: () => now })
  assert.equal(pack.render(fixture.root, "", "ses_1"), null)
  const result = pack.inspect(fixture.root, "", "ses_1")
  assert.equal(result.reason, "spec-locked")
  assert.equal(result.lockedBy, "ses_2")
  assert.equal(result.lockSource, file)
  assert.equal(result.specPath, fixture.spec)
  // the owner itself still gets its pack
  assert.match(pack.render(fixture.root, "", "ses_2"), /replace the lookup depth/)
})

test("an expired lock is ignored and can be superseded", () => {
  const fixture = workspace()
  const now = 30_000
  writeLock(fixture, "spec-a", { owner: "ses_2", specPath: fixture.spec, updatedAt: now - 120_000, expiresAt: now - 1 })
  const pack = createEntryPack({ env: {}, now: () => now })
  assert.match(pack.render(fixture.root, "", "ses_1"), /replace the lookup depth/)
  assert.equal(pack.inspect(fixture.root, "", "ses_1").reason, "ready")
})

test("an owner hit renews the lock with its original lease", () => {
  const fixture = workspace()
  let now = 1_000
  const file = writeLock(fixture, "spec-a", { owner: "ses_1", specPath: fixture.spec, updatedAt: 500, expiresAt: 500 + 60_000 })
  const pack = createEntryPack({ env: {}, now: () => now })
  pack.render(fixture.root, "", "ses_1")
  const renewed = JSON.parse(readFileSync(file, "utf8"))
  assert.equal(renewed.updatedAt, 1_000)
  assert.equal(renewed.expiresAt, 1_000 + 60_000)
  // a cache hit inside the TTL does not rewrite the file again
  now = 1_500
  const before = statSync(file).mtimeMs
  pack.render(fixture.root, "", "ses_1")
  assert.equal(statSync(file).mtimeMs, before)
})

test("release removes only one owner's locks and drops its cache", () => {
  const fixture = workspace()
  const other = join(fixture.prefixDir, "spec-b.md")
  writeFileSync(other, SPEC)
  const mine = writeLock(fixture, "spec-a", { owner: "ses_1", specPath: fixture.spec, updatedAt: 1, expiresAt: 2_000_000_000_000 })
  const theirs = writeLock(fixture, "spec-b", { owner: "ses_2", specPath: other, updatedAt: 1, expiresAt: 2_000_000_000_000 })
  const pack = createEntryPack({ env: {} })
  assert.ok(pack.render(fixture.root, "", "ses_1"))
  // no directory: the resolver falls back to the last docs root used by this session
  assert.deepEqual(pack.release(undefined, "ses_1"), [mine])
  assert.equal(existsSync(mine), false)
  assert.equal(existsSync(theirs), true)
  assert.deepEqual(pack.release(fixture.root, "ses_1"), [])
  assert.deepEqual(pack.release(fixture.root, ""), [])
})

test("mentionPrefix reads the latest user turn and ignores entry-pack noise", () => {
  assert.equal(mentionPrefix([{ role: "user", content: "@foo-looper-milestone 看图" }]), "foo")
  assert.equal(mentionPrefix([{ role: "user", content: [{ type: "text", text: '<skill_content name="bar-looper-milestone">' }] }]), "bar")
  assert.equal(mentionPrefix([
    { role: "user", content: "@foo-looper-milestone" },
    { role: "user", content: "<entry-pack>\nspec: .vscode/docs/bar/...\n参考: bar-looper-milestone/references/ship.md" },
  ]), "foo")
  assert.equal(mentionPrefix([{ role: "assistant", content: "@bar-looper-milestone" }]), "")
  assert.equal(mentionPrefix([{ role: "user", content: "继续" }]), "")
  assert.equal(mentionPrefix(null), "")
})

test("diagnostics explain missing and ambiguous pointers without exposing the spec body", () => {
  const fixture = workspace()
  const other = join(fixture.docsRoot, "other")
  mkdirSync(other, { recursive: true })
  writeFileSync(join(other, ".active-spec"), "missing.md\n")
  const pack = createEntryPack({ env: {} })
  assert.equal(pack.inspect(fixture.root).reason, "ambiguous-prefix")
  assert.equal(pack.inspect(join(fixture.root, "other")).reason, "invalid-pointer")
  const result = pack.inspect(join(fixture.root, "demo"))
  assert.equal(result.reason, "ready")
  assert.equal(result.specPath, fixture.spec)
  assert.equal(result.prefix, "demo")
  assert.equal(result.status, "施工中")
  assert.equal(result.sections.length, 3)
  assert.doesNotMatch(JSON.stringify(result), /是否回滚/)
  const pinned = createEntryPack({ env: { NEURON_LOOPER_PREFIX: "absent" } })
  assert.equal(pinned.inspect(join(fixture.root, "demo")).reason, "pinned-prefix-not-found")
})

test("diagnostics distinguish absent sections, insufficient budget and truncation", () => {
  const fixture = workspace(`## ▶ 状态头\n${"长".repeat(5000)}\n`)
  const scoped = createEntryPack({ env: {}, maxBytes: 1200 })
  assert.deepEqual(scoped.inspect(fixture.root).truncated, ["## ▶ 状态头"])
  assert.equal(createEntryPack({ env: {}, maxBytes: 64 }).inspect(fixture.root).reason, "budget-too-small")
  writeFileSync(fixture.spec, "没有控制块\n")
  assert.equal(createEntryPack({ env: {} }).inspect(fixture.root).reason, "no-control-sections")
})

test("diagnostic CLI previews the selected spec without emitting its body", () => {
  const fixture = workspace()
  const run = spawnSync(process.execPath, [fileURLToPath(new URL("./entry-pack.js", import.meta.url)), fixture.root], {
    encoding: "utf8",
    // host home variables cleared; the selected spec is workspace-local either way
    env: { ...process.env, HOME: "", USERPROFILE: "", XDG_CONFIG_HOME: "", NEURON_LOOPER_PREFIX: "demo" },
  })
  assert.equal(run.status, 0)
  assert.equal(JSON.parse(run.stdout).specPath, fixture.spec)
  assert.doesNotMatch(run.stdout, /是否回滚/)
})

test("skill roots are ordered: .vscode, .opencode, then the user OpenCode root", () => {
  const local = [join("/w", ".vscode", "skills"), join("/w", ".opencode", "skills")]
  assert.deepEqual(skillRoots("/w", { HOME: "/h" }), [...local, join("/h", ".config", "opencode", "skills"), join("/h", ".codex", "skills"), join("/h", ".gemini", "skills")])
  assert.deepEqual(skillRoots("/w", { HOME: "/h", XDG_CONFIG_HOME: "/x" })[2], join("/x", "opencode", "skills"))
  assert.deepEqual(skillRoots("/w", {}), local)
  assert.deepEqual(skillRoots("/w", { USERPROFILE: "/u" })[2], join("/u", ".config", "opencode", "skills"))
  assert.deepEqual(skillRoots("/w", { NEURON_LOOPER_SKILLS_ROOTS: ["/a", "/b"].join(delimiter) }), ["/a", "/b"])
})

test("roots are walked in order, instance before core inside each root", () => {
  const fixture = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段规则: gates"))
  const home = mkdtempSync(join(tmpdir(), "ep-home-"))
  const user = join(home, ".config", "opencode", "skills", "neuron-looper-core", "references")
  mkdirSync(user, { recursive: true })
  writeFileSync(join(user, "gates.md"), "user core")
  const pack = createEntryPack({ env: { HOME: home } })
  assert.equal(pack.inspect(fixture.root).stageReference, join(user, "gates.md"))
  const local = join(fixture.root, ".opencode", "skills", "neuron-looper-core", "references")
  mkdirSync(local, { recursive: true })
  writeFileSync(join(local, "gates.md"), "project core")
  pack.reset()
  assert.equal(pack.inspect(fixture.root).stageReference, join(local, "gates.md"))
  const inst = join(home, ".config", "opencode", "skills", "demo-looper-milestone", "references")
  mkdirSync(inst, { recursive: true })
  writeFileSync(join(inst, "gates.md"), "global instance copy")
  pack.reset()
  // a global instance copy must not beat a project-local core
  assert.equal(pack.inspect(fixture.root).stageReference, join(local, "gates.md"))
  const localInst = join(fixture.root, ".opencode", "skills", "demo-looper-milestone", "references")
  mkdirSync(localInst, { recursive: true })
  writeFileSync(join(localInst, "gates.md"), "project instance copy")
  pack.reset()
  // inside one root the instance beats that root's core
  assert.equal(pack.inspect(fixture.root).stageReference, join(localInst, "gates.md"))
  rmSync(join(local, "gates.md"))
  rmSync(join(localInst, "gates.md"))
  pack.reset()
  // no project-local copy left: the global instance beats the global core
  assert.equal(pack.inspect(fixture.root).stageReference, join(inst, "gates.md"))
})

test("a missing or unknown stage marker renders the restart line", () => {
  const pack = createEntryPack({ env: {} })
  for (const spec of [SPEC, SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段: building")]) {
    const fixture = workspace(spec)
    assert.equal(pack.inspect(fixture.root).stage, null)
    assert.match(pack.render(fixture.root), /阶段: 缺失或未知 → 设为 brainstorm/)
  }
  const ok = workspace(SPEC.replace("- 状态: 施工中", "- 状态: 施工中\n- 阶段: testify"))
  assert.doesNotMatch(pack.render(ok.root), /缺失或未知/)
})
