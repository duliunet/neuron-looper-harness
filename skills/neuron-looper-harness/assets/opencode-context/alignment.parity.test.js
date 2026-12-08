import test from "node:test"
import assert from "node:assert/strict"
import { spawnSync } from "node:child_process"
import { existsSync, mkdtempSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import { genomeAlignment } from "./alignment.js"

const HERE = dirname(fileURLToPath(import.meta.url))
const GATE = join(HERE, "..", "..", "..", "neuron-looper-core", "scripts", "term-gate.py")
const PYTHON = process.env.PYTHON || "python3"

const GENOME = `| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user | confirmed | 约束 | 根 |  |
| T02 | Retry cap | Retry three times. | counted | 3 | user | confirmed | 约束 | 根 |  |`

const spec = (terms, basis) => `## ▶ 状态头

- 状态: 施工中
- 阶段: engineering

## 术语与口径

${terms}

## 做法

依据：${basis}
`

const TERMS = `| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T01 | Deadline | Fail after the limit. | timed at caller | 3 | user | confirmed |`

const PARENT_GENOME = `| ID | Term | Definition | Decision method | Thresholds | Source | Status | 类别 | 根/长 | 父词 |
|---|---|---|---|---|---|---|---|---|---|
| T01 | 请求 | 一个请求。 | 读表 | n/a | user | confirmed | 约束 | 根 |  |
| T02 | 重试请求 | 重试时的请求。 | 读表 | n/a | user | confirmed | 约束 | 根 |  |`

const CASES = [
  ["matching", spec(TERMS, "Deadline"), GENOME],
  ["definition drift", spec(TERMS.replace("Fail after the limit.", "Fail at once."), "Deadline"), GENOME],
  ["no terms, no citation", "## ▶ 状态头\n\n- 状态: 施工中\n", GENOME],
  ["missing terms section", "## 做法\n\n依据：Deadline\n", GENOME],
  ["unparsable table", "## 术语与口径\n\n| 术语 | 定义 |\n|---|---|\n| Deadline | x |\n\n## 做法\n\n依据：Deadline\n", GENOME],
  ["parent inside copied child", spec(`| ID | Term | Definition | Decision method | Thresholds | Source | Status |
|---|---|---|---|---|---|---|
| T02 | 重试请求 | 重试时的请求。 | 读表 | n/a | user | confirmed |`, "重试请求"), PARENT_GENOME],
  ["retired row", spec(TERMS, "Deadline"), GENOME.replace("| confirmed |", "| retired |")],
]

function pythonVerdict(specText, genomeText) {
  const dir = mkdtempSync(join(tmpdir(), "align-parity-"))
  const genome = join(dir, "demo.genome.md")
  const specFile = join(dir, "spec.md")
  writeFileSync(genome, genomeText)
  writeFileSync(specFile, specText)
  const run = spawnSync(PYTHON, [GATE, genome, "--spec", specFile, "--summary"], { encoding: "utf8", timeout: 30000 })
  if (run.error) return null
  const m = run.stdout.match(/Genome alignment: \S+ (OK|DRIFT|N\/A|MISSING-TERMS|UNPARSABLE|MISSING)(?: \((\d+) rows?\)| \((\d+)\))?/)
  return m ? { status: m[1], count: Number(m[2] ?? m[3] ?? 0) } : null
}

test("alignment.js and term-gate.py agree on the same fixtures", (t) => {
  if (!existsSync(GATE)) {
    t.skip("term-gate.py is not beside this deployed bundle (source-only parity test)")
    return
  }
  const probe = spawnSync(PYTHON, ["--version"], { encoding: "utf8" })
  if (probe.error) {
    t.skip(`python unavailable: ${PYTHON}`)
    return
  }
  for (const [name, specText, genomeText] of CASES) {
    const js = genomeAlignment(specText, genomeText)
    const py = pythonVerdict(specText, genomeText)
    assert.ok(py, `${name}: Python produced no alignment line`)
    assert.equal(js.status, py.status, `${name}: status js=${js.status} py=${py.status}`)
    if (js.status === "OK" || js.status === "DRIFT") {
      assert.equal(js.count, py.count, `${name}: count js=${js.count} py=${py.count}`)
    }
  }
})
