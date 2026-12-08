import test from "node:test"
import assert from "node:assert/strict"
import { genomeAlignment, parseGenome, termsSection } from "./alignment.js"

const GENOME = `| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user:test | confirmed | 约束 | 根 |  |`

const SPEC = `## ▶ 状态头

- 状态: 施工中
- 阶段: engineering

## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user:test | confirmed |

## 做法

依据：Deadline
`

test("matching spec rows report OK", () => {
  assert.deepEqual(genomeAlignment(SPEC, GENOME), { status: "OK", count: 1, detail: "" })
})

test("a changed definition reports DRIFT", () => {
  const spec = SPEC.replace("Fail after the limit.", "Fail immediately.")
  const result = genomeAlignment(spec, GENOME)
  assert.equal(result.status, "DRIFT")
  assert.equal(result.count, 1)
  assert.match(result.detail, /T01 definition differs/)
})

test("a spec with no terms section and no citation is N/A", () => {
  assert.equal(genomeAlignment("## ▶ 状态头\n\n- 状态: 施工中\n", GENOME).status, "N/A")
})

test("a spec citing a term without the section is MISSING-TERMS", () => {
  assert.equal(genomeAlignment("## 做法\n\n依据：Deadline\n", GENOME).status, "MISSING-TERMS")
})

test("a terms section without an ID table is UNPARSABLE when terms are cited", () => {
  const spec = "## 术语与口径\n\n| 术语 | 定义 |\n|---|---|\n| Deadline | x |\n\n## 做法\n\n依据：Deadline\n"
  assert.equal(genomeAlignment(spec, GENOME).status, "UNPARSABLE")
})

test("a fenced template before the real section is ignored", () => {
  const spec = "```md\n## Terms & definitions\n| ID | Term | Definition |\n|---|---|---|\n| T01 | Deadline | wrong |\n```\n\n" + SPEC
  assert.equal(genomeAlignment(spec, GENOME).status, "OK")
})

test("a sub-heading inside the section does not truncate it", () => {
  const spec = SPEC.replace("## 做法", "### 说明\nstill the same table\n\n## 做法")
  assert.equal(genomeAlignment(spec, GENOME).status, "OK")
  assert.match(termsSection(spec).join("\n"), /T01/)
})

test("a genome row cited by name but not copied is DRIFT", () => {
  const genome = GENOME + "\n| T02 | Retry cap | Retry three times. | counted | 3 | user:test | confirmed | 约束 | 根 |  |"
  const spec = SPEC + "\nHonor Retry cap.\n"
  const result = genomeAlignment(spec, genome)
  assert.equal(result.status, "DRIFT")
  assert.match(result.detail, /T02 cited but not copied/)
})

test("Chinese column headers are recognised", () => {
  const genome = `| ID | 术语 | 定义 | 判法 | 阈值 | 来源 | 状态 | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时即失败。 | 计时 | 3 | user | confirmed | 约束 | 根 |  |`
  const spec = `## 术语与口径

| ID | 术语 | 定义 | 判法 | 阈值 | 来源 | 状态 |
|---|---|---|---|---|---|---|
| T01 | 请求时限 | 超时即失败。 | 计时 | 3 | user | confirmed |

## 做法

依据：请求时限
`
  assert.deepEqual(genomeAlignment(spec, genome), { status: "OK", count: 1, detail: "" })
})

test("a parent name inside a copied child name is not drift", () => {
  const genome = `| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | 请求 | 一个请求。 | 读表 | n/a | user | confirmed |
| T02 | 重试请求 | 重试时的请求。 | 读表 | n/a | user | confirmed |`
  const spec = `## 术语与口径

| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T02 | 重试请求 | 重试时的请求。 | 读表 | n/a | user | confirmed |

## 做法

依据：重试请求
`
  assert.deepEqual(genomeAlignment(spec, genome), { status: "OK", count: 1, detail: "" })
})

test("a retired genome row is drift", () => {
  const genome = `| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user | retired |`
  const result = genomeAlignment(SPEC, genome)
  assert.equal(result.status, "DRIFT")
  assert.match(result.detail, /T01 is retired/)
})

test("parseGenome reads the canonical columns", () => {
  const rows = parseGenome(GENOME)
  assert.equal(rows.get("T01").name, "Deadline")
  assert.equal(rows.get("T01").method, "timed at caller")
})
