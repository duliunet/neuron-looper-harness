// spec-lock.js — advisory per-spec session lock, read side (skeleton v61).
//
// The CLI (`neuron-looper-harness/scripts/spec-lock.py`) owns acquire / release /
// heartbeat / status / gc; this module reads locks, and renews or releases only
// the session's own claim in the writer's shape (it never creates one), so the entry pack can prefer the session's own spec and refuse another
// session's live claim. The lock is advisory: it never blocks spec reads or
// writes, it only decides which spec the entry pack injects.
//
// Layout: <docs>/<prefix>/.spec-locks/<spec-stem>.json
// Fields: owner · specPath · prefix · updatedAt (ms) · expiresAt (ms) · pid · host
//
// Everything here fails closed to "no lock": a missing directory, an unreadable
// or malformed file is treated as absent, never as an error.

import { readFileSync, readdirSync, renameSync, statSync, unlinkSync, writeFileSync } from "node:fs"
import { basename, dirname, join } from "node:path"

export const LOCK_DIR_NAME = ".spec-locks"
export const DEFAULT_TTL_MS = 30 * 60 * 1000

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

const isFiniteNumber = (value) => typeof value === "number" && Number.isFinite(value)

export function lockPathFor(specPath) {
  const stem = basename(String(specPath)).replace(/\.md$/i, "")
  return join(dirname(String(specPath)), LOCK_DIR_NAME, `${stem}.json`)
}

export function readLock(file) {
  try {
    const parsed = JSON.parse(readFileSync(file, "utf8"))
    if (!parsed || typeof parsed.owner !== "string" || !parsed.owner) return null
    if (!isFiniteNumber(parsed.updatedAt) || !isFiniteNumber(parsed.expiresAt)) return null
    return {
      owner: parsed.owner,
      specPath: typeof parsed.specPath === "string" ? parsed.specPath : "",
      prefix: typeof parsed.prefix === "string" ? parsed.prefix : "",
      updatedAt: parsed.updatedAt,
      expiresAt: parsed.expiresAt,
      pid: isFiniteNumber(parsed.pid) ? parsed.pid : null,
      host: typeof parsed.host === "string" ? parsed.host : "",
    }
  } catch {
    return null
  }
}

export function lockExpired(lock, now) {
  return !lock || lock.expiresAt <= now
}

// Every readable lock under <docsDir>/<prefix>/.spec-locks/. A malformed file is
// skipped; one unreadable prefix directory never hides the others.
export function listLocks(docsDir) {
  const found = []
  let prefixes = []
  try {
    prefixes = readdirSync(docsDir, { withFileTypes: true }).filter((entry) => entry.isDirectory()).map((entry) => entry.name)
  } catch {
    return found
  }
  for (const prefix of prefixes) {
    const lockDir = join(docsDir, prefix, LOCK_DIR_NAME)
    let names = []
    try {
      names = readdirSync(lockDir).filter((name) => name.endsWith(".json"))
    } catch {
      continue
    }
    for (const name of names) {
      const file = join(lockDir, name)
      const lock = readLock(file)
      if (lock) found.push({ file, lock, prefix })
    }
  }
  return found
}

// Newest live lock held by this session; null when it holds none.
export function ownLock(docsDir, sessionID, now) {
  const owner = String(sessionID ?? "")
  if (!owner) return null
  return listLocks(docsDir)
    .filter((entry) => entry.lock.owner === owner && !lockExpired(entry.lock, now))
    .sort((a, b) => b.lock.updatedAt - a.lock.updatedAt)[0] ?? null
}

export function writeLock(file, lock) {
  const temp = `${file}.tmp-${process.pid}`
  const body = JSON.stringify({
    owner: lock.owner,
    specPath: lock.specPath,
    prefix: lock.prefix,
    updatedAt: lock.updatedAt,
    expiresAt: lock.expiresAt,
    pid: lock.pid,
    host: lock.host,
  })
  writeFileSync(temp, `${body}\n`, "utf8")
  renameSync(temp, file)
}

// Renew in place, preserving the lease the CLI was asked for. A lock written by
// hand with a zero lease falls back to the default rather than living forever.
export function touchLock(file, lock, now) {
  if (!isFile(file)) return null
  const lease = lock.expiresAt - lock.updatedAt
  const next = {
    ...lock,
    updatedAt: now,
    expiresAt: now + (lease > 0 ? lease : DEFAULT_TTL_MS),
  }
  writeLock(file, next)
  return next
}

// Remove every lock this session owns under <docsDir>. Returns the removed
// paths; a missing or unreadable tree is simply nothing to do.
export function releaseLocks(docsDir, sessionID) {
  const owner = String(sessionID ?? "")
  if (!owner || !docsDir) return []
  const removed = []
  for (const entry of listLocks(docsDir)) {
    if (entry.lock.owner !== owner) continue
    try {
      unlinkSync(entry.file)
      removed.push(entry.file)
    } catch {}
  }
  return removed
}
