// alignment.js — spec ↔ genome alignment for the entry pack (v79, bundle 2.2.0).
//
// The pack renders one line per request:
//   Genome alignment: OK (4 rows) · <genome path>
//   Genome alignment: DRIFT (7) — align the spec's Terms rows before writing
// Status tokens are machine-readable and language-neutral; the surrounding words stay English
// because this file ships with a generic skill.
//
// The rules mirror neuron-looper-core/scripts/term-gate.py item 4 (the Python checker remains
// the authority at gates). Keep the two spellings of a status in step:
//   OK · DRIFT · MISSING-TERMS · UNPARSABLE · N/A

const TERMS_HEADING = /^(#+)\s+.*(?:Terms|术语与口径|术语与定义|术语表)/i
const FENCE = /^\s*(`{3,}|~{3,})/
const ID = /\bT\d{2,}\b/

const HEADER = {
  term: "name", "名称": "name", "术语": "name",
  definition: "def", "定义": "def",
  "decision method": "method", "判法": "method",
  thresholds: "thr", "阈值": "thr",
  status: "status", "状态": "status", source: "src", "来源": "src",
}

const norm = (s) => String(s ?? "").replace(/[`*]/g, "").replace(/\s+/g, " ").trim()

// Same line count as the source; fenced blocks become empty strings.
export function stripFences(markdown) {
  const lines = String(markdown ?? "").split(/\r?\n/)
  let fence = null
  return lines.map((line) => {
    const mark = FENCE.exec(line)
    if (fence) {
      if (mark && mark[1][0] === fence[0] && mark[1].length >= fence.length) fence = null
      return ""
    }
    if (mark) {
      fence = mark[1]
      return ""
    }
    return line
  })
}

// [start, level, end) of the Terms section; end is the next heading of the same or a higher level.
function termsLevels(lines) {
  let start = -1
  let level = 0
  for (let i = 0; i < lines.length; i += 1) {
    const m = /^(#+)\s/.exec(lines[i])
    if (!m) continue
    if (start < 0) {
      if (TERMS_HEADING.test(lines[i])) {
        start = i
        level = m[1].length
      }
    } else if (m[1].length <= level) {
      return [start, level, i]
    }
  }
  return start < 0 ? [-1, 0, -1] : [start, level, lines.length]
}

export function termsSection(markdown) {
  const lines = stripFences(markdown)
  const [start, , end] = termsLevels(lines)
  return start < 0 ? [] : lines.slice(start + 1, end)
}

function outsideTerms(markdown) {
  const lines = stripFences(markdown)
  const [start, , end] = termsLevels(lines)
  return start < 0 ? lines : lines.slice(0, start).concat(lines.slice(end))
}

export function parseGenome(markdown) {
  const rows = new Map()
  let cols = null
  for (const line of stripFences(markdown)) {
    if (!line.startsWith("|")) continue
    const cells = line.replace(/\\\|/g, "\u0000").split("|").map((cell) => cell.trim().replace(/\u0000/g, "|"))
    if (!cols) {
      if (cells.includes("ID")) {
        cols = {}
        cells.forEach((cell, index) => {
          const key = HEADER[cell.toLowerCase()] ?? HEADER[cell]
          if (key) cols[key] = index
        })
      }
      continue
    }
    if (!/^T\d+$/.test(cells[1] ?? "")) continue
    const row = {}
    for (const [key, index] of Object.entries(cols)) row[key] = cells[index] ?? ""
    rows.set(cells[1], row)
  }
  return rows
}

export function parseSpecTerms(lines) {
  let cols = null
  const rows = new Map()
  for (const line of lines) {
    if (!line.startsWith("|")) continue
    const cells = line.replace(/\\\|/g, "\u0000").split("|").map((cell) => cell.trim().replace(/\u0000/g, "|"))
    if (!cols) {
      if (cells.includes("ID")) {
        cols = {}
        cells.forEach((cell, index) => {
          const key = HEADER[cell.toLowerCase()] ?? HEADER[cell]
          if (key) cols[key] = index
        })
      }
      continue
    }
    if (!/^T\d+$/.test(cells[1] ?? "")) continue
    const row = {}
    for (const [key, index] of Object.entries(cols)) row[key] = cells[index] ?? ""
    rows.set(cells[1], row)
  }
  return { rows, fields: new Set(Object.keys(cols ?? {})) }
}

export function genomeAlignment(specText, genomeText) {
  const genome = parseGenome(genomeText)
  const terms = termsSection(specText)
  const body = outsideTerms(specText).join("\n")
  const names = [...genome.values()].map((row) => norm(row.name)).filter(Boolean)
  const citesSomething = ID.test(body) || names.some((name) => body.includes(name))

  if (terms.length === 0) {
    return citesSomething ? { status: "MISSING-TERMS", count: 1, detail: "no Terms section" }
      : { status: "N/A", count: 0, detail: "no terms cited" }
  }
  const { rows, fields } = parseSpecTerms(terms)
  if (rows.size === 0) {
    return genome.size > 0 && citesSomething ? { status: "UNPARSABLE", count: 1, detail: "no ID table" }
      : { status: "N/A", count: 0, detail: "no terms cited" }
  }

  let drift = 0
  let first = ""
  for (const [id, specRow] of rows) {
    const genomeRow = genome.get(id)
    if (!genomeRow) {
      drift += 1
      first ||= `${id} missing from genome`
      continue
    }
    if (/retired|作废/i.test(genomeRow.status ?? "")) {
      drift += 1
      first ||= `${id} is retired`
      continue
    }
    for (const [field, label] of [["name", "name"], ["def", "definition"], ["method", "method"], ["thr", "threshold"]]) {
      if (!fields.has(field)) {
        if (field === "name" || field === "def") {
          drift += 1
          first ||= `${id} ${label} column missing`
        }
        continue
      }
      const sv = norm(specRow[field])
      const gv = norm(genomeRow[field])
      if (gv && !sv) {
        drift += 1
        first ||= `${id} ${label} not copied`
      } else if (sv && !gv) {
        drift += 1
        first ||= `${id} ${label} not in genome`
      } else if (sv !== gv) {
        drift += 1
        first ||= `${id} ${label} differs`
      }
    }
  }
  const citedIds = new Set(body.match(/\bT\d{2,}\b/g) ?? [])
  const embeddedNames = [...rows.values()].map((row) => norm(row.name)).filter(Boolean)
  for (const [id, genomeRow] of genome) {
    if (rows.has(id)) continue
    const name = norm(genomeRow.name)
    // A parent name is a substring of a longer, already-copied child name (请求 ⊂ 重试请求).
    const nameOnly = name && body.includes(name) && !embeddedNames.some((other) => other !== name && other.includes(name))
    if (citedIds.has(id) || nameOnly) {
      drift += 1
      first ||= `${id} cited but not copied`
    }
  }
  return drift
    ? { status: "DRIFT", count: drift, detail: first }
    : { status: "OK", count: rows.size, detail: "" }
}
