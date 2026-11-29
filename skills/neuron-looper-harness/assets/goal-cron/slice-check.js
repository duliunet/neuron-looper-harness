// slice-check.js — before goal_complete / goal_pause, run the harness slice exit gate
// (`gate.sh slice <spec>`: testify✓ / review evidence / 已完成 x/y≈p%, legacy 剩余 accepted) on the session spec.
// Read-only. Anything unresolved (no spec, no gate script, no python, no slice record,
// timeout) returns null = skip silently; only a found slice record with missing items refuses.
import { spawnSync } from "node:child_process"
import { existsSync } from "node:fs"
import { dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"

const HERE = dirname(fileURLToPath(import.meta.url))
const REL = join("neuron-looper-harness", "scripts", "gate.py")

export function findGateScript(specPath, env = process.env) {
  if (env.NEURON_LOOPER_GATE && existsSync(env.NEURON_LOOPER_GATE)) return env.NEURON_LOOPER_GATE
  let dir = dirname(resolve(specPath))
  for (let i = 0; i < 8; i++) {
    for (const base of [join(dir, "skills"), join(dir, ".vscode", "skills")]) {
      const candidate = join(base, REL)
      if (existsSync(candidate)) return candidate
    }
    const up = dirname(dir)
    if (up === dir) break
    dir = up
  }
  const canonical = resolve(HERE, "..", "..", "scripts", "gate.py")
  if (existsSync(canonical)) return canonical
  const user = join(env.XDG_CONFIG_HOME || join(env.HOME || "", ".config"), "opencode", "skills", REL)
  return env.HOME && existsSync(user) ? user : null
}

export function runSliceGate(specPath, { run = spawnSync, script = findGateScript(specPath) } = {}) {
  if (!specPath || !script) return null
  let proc
  try {
    proc = run("python3", [script, "slice", specPath, "--json"], { encoding: "utf8", timeout: 10000 })
  } catch {
    return null
  }
  if (!proc || proc.error || proc.status === null) return null
  let data
  try {
    data = JSON.parse(proc.stdout || "")
  } catch {
    return null
  }
  if (!data.found || proc.status === 0) return null
  return { slice: data.slice, missing: data.missing ?? [], errors: data.errors ?? [], format: data.format ?? "" }
}

export function sliceRefusal(tool, result) {
  const lines = [
    `${tool} 已拒绝：当前切片 [${result.slice}] 出口证据不全（gate.sh slice BLOCKED）。`,
    ...result.errors.map((e) => `- ${e}`),
    "先补齐：testify✓ → 冒烟 → 独立评审（review.md 路径或评审子会话 ses_…）→ 在切片记录写 已完成 x/y≈p%（剩 n 项）· 下一步（百分比须与 x/y 一致），再重跑 `gate.sh slice <spec>`，然后再调用。",
  ]
  if (result.format) lines.push(`格式见: ${result.format}`)
  return lines.join("\n")
}
