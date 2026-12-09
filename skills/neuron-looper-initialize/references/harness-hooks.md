# Harness capability probe and entry-anchor hook

> neuron-looper-initialize reference. **Read when**: generating or upgrading a milestone; deciding whether the current agent can re-inject the entry anchor on every turn. Entry point: `references/toolchain-probes.md`; this file is the hook detail.

## Why this exists

A milestone's entry anchor — the working spec's status head plus, when present, the current
slice card — is read when a session starts. A per-turn hook keeps it present through long
sessions and context compaction. A hook is an optimization, never a dependency: the anchor
must stay readable from disk, and the harness's instruction file must carry the one-line
read rule. If the hook disappears, the loop degrades to one extra read, not to a lost state.

## 1. Detect the harness (read-only)

Check environment variables, config directories and instruction-file names. Do not edit
anything during the probe.

| Signal | Harness |
|---|---|
| `OPENCODE`, `~/.config/opencode/`, `opencode` on `PATH` | OpenCode |
| `CODEX_HOME`, `~/.codex/`, `AGENTS.md` | Codex |
| `GEMINI_CLI`, `~/.gemini/`, a `GEMINI.md` | Gemini CLI |
| no signal | unknown — ask the user, never guess |

## 2. Probe hook capability

Probe the mechanism, not the documentation. A capability counts as `green` only when a live
read-only probe shows the hook surface; otherwise `red` or `unverified`.

| Harness | Per-turn context hook | Probe |
|---|---|---|
| OpenCode | plugin `ctx.session.hook("context", …)` appending a trailing message to `event.messages` | list the plugins directory; inspect the plugin API for `session.hook` and a `context` event carrying a `messages` array. Never inject through `system`: it is the first message of every request, so any edit there drops the provider's whole prompt-cache prefix |
| Codex | none — instruction file only | record `red` |
| Gemini CLI | hooks in the settings file, version-dependent | read the settings file and the CLI version; no evidence → `unverified` |
| unknown | ask | `unverified` |

If the probe would require editing config or restarting the session, stop at `unverified` and
choose the fallback. Never install an adapter as part of the probe.

## 3. Decide — one question to the user

| Mode | Meaning | Preconditions |
|---|---|---|
| **A · inject** | an adapter pushes the anchor into every request | probe `green`; the instance has a machine-readable anchor and pointer file; explicit user consent to touch global config |
| **B · session-start read** | instruction file says "read the anchor first"; no hook | always available; **default** |
| **C · manual** | the user triggers the anchor read | user's choice |

Ask once, state the consequence of each mode, and default to B. A is never chosen silently:
it edits global configuration and affects every project on the machine.

If the instance has no machine-readable anchor yet, choose B and record the missing anchor as
a follow-up. Do not invent an anchor to justify A.

## 4. Adapter contract (mode A)

The only installable mode-A provider is the OpenCode `opencode-context` bundle
(`neuron-looper-harness/assets/opencode-context/`, copied by hand per its `README.md`; see
`references/machine-migration.md` §3 ③). The standalone `hook-anchor` adapter was retired on
2026-10-31: it duplicated the bundle's entry pack and checkpoint. Other agents implement the
contract below themselves or stay on mode B.

- Read the instance's pointer file; no pointer → inject nothing.
- Read only the configured anchor sections (default: status head, slice card, pending decisions), never the whole spec.
- Render one phase line from the state head's `阶段` value (legacy `阶段规则` accepted): phase · next artifact · reference, from a static map in the plugin. A missing, duplicate or unknown value renders the restart line (`阶段: 缺失或未知 → 设为 brainstorm，回讨论态重新开始`, plugin 2.3.0) — never guess a phase.
- Render one `Genome alignment:` line per request: `alignment.js` compares the spec's Terms table with the instance genome and emits `OK` / `DRIFT` / `N/A` / `MISSING-TERMS` / `UNPARSABLE`. The Python checker stays the authority at gates; the injected line is the per-turn reminder, and a missing genome is `N/A`, never a guess. An unchanged full pack is suppressed after its first injection, but a compact `[entry-anchor]` line (spec · phase · alignment) is appended every turn.
- Inject at most ~1 KB, labelled with its source and modification time.
- If the spec is newer than the anchor, append one stale-warning line.
- Fail closed: a read or parse error becomes one short line; never throw, never block the session.
- Additive and idempotent: never replace another hook's output; running it twice yields one copy.

## 5. Record the decision

Write one line into the instance's `references/repo-map.md` (create it when absent):

```
Harness hook | <harness> | <A|B|C> | <adapter path or none> | <green|red|unverified>
```

Upgrade mode re-probes: the agent may have changed since generation. If the recorded mode is
A but the probe is now red, fall back to B, update the line, and say so in the upgrade report.
`green` in this line is the **adapter's** status, not the probe's (the probe result is carried by
the `A|B|C` field): it means the adapter's own self-test passed (`node --test` in its directory).
A directory that was copied but never self-tested is `unverified`; a failing suite is `red` and
drops the mode to B. Injected behavior is a first-loop spot check, never the record's gate — a
session that never enters the loop legitimately shows no injection, and that is not evidence of
a broken hook.

## 6. Never

- Never edit global configuration without explicit consent.
- Never make the hook the only copy of the anchor.
- Never inject the whole spec.
- Never let a hook failure block or slow the session.

## 7. Plugin upgrades are contract changes

The per-turn hook plugin and this skill's hook contract are one artifact in two places: the
plugin decides what is injected and which project it comes from, and this skill tells the next
generation what to expect. Upgrading one without the other leaves a stale contract that is
invisible until a session reads the wrong spec.

A plugin change counts as an upgrade when it alters any of: the injected pack (sections, budget,
labels), the project / prefix resolution, the injection channel, the checkpoint cadence or scope,
the adapter config keys, the installer, or the probe.

Every such upgrade lands in the same pass with:

1. this file updated — the contract, the resolution order, and any new invariant;
2. a `CHANGELOG.md` entry (`archive/versions.md` is frozen after v76; bump `core_min` only when instances must change);
3. the `references/checklist.md` audit row;
4. `references/machine-migration.md` / install docs when the installer or probe changed;
5. the plugin's own test suite green (`node --test` in its directory); an installed copy is
   `unverified` until that suite passes.

The reverse also holds: changing this skill's hook contract without changing the plugin is
incomplete, because the next session will describe behavior the plugin does not implement.

### Harness matrix and the install boundary (v61)

A probe is a precondition, not a formality: an install round begins by detecting the harness and
probing its hook surface read-only. What may be built differs per harness.

| Harness | Hook probe | What this round may construct / install | Entry pack | Spec lock |
|---|---|---|---|---|
| OpenCode | plugin `ctx.session.hook("context", …)`; `green` only from a live read | the `opencode-context` bundle (entry pack + compaction recovery + checkpoint + spec-lock renew / release) — **only** with a `green` probe **and** explicit user consent; the same round runs `node --test` in the bundle directory | injected per request | the bundle reads the session's lock (`spec-locked` blocks injection) |
| Codex | none — instruction file only (`red`) | nothing; no plugin is written or installed | B: instruction file + a deliberate spec read | `neuron-looper-harness/scripts/spec-lock.py` (optional) |
| Gemini CLI | hooks in the settings file, version-dependent (`unverified` unless proven) | nothing in this round | B / C | `neuron-looper-harness/scripts/spec-lock.py` (optional) |
| unknown | ask the user (`unverified`) | nothing; never guess | B / C | `neuron-looper-harness/scripts/spec-lock.py` (optional) |

Rules:

- A newer bundle version is never a reason to build a plugin for a harness whose hook surface
  was not proven. Unproven → B/C, record it, stop.
- The `opencode-context` bundle is OpenCode-only and must not be installed on another harness. Record
  `opencode-context=skipped` (the user declined) or `opencode-context=not applicable` (the harness cannot host
  it); never install "just to try".
- One version round is one test round: a bundle change ships only with `node --test` green in the
  same pass, and an installed copy stays `unverified` until that suite passes on the installed
  directory.
- The spec lock is harness-independent. On a harness without the hook, the CLI is the whole
  mechanism; on OpenCode the plugin reads what the CLI wrote and renews / releases its own
  session's claim, never creating one.

### Advisory spec lock contract (v61)

Two sessions can share one workspace. Without a claim, each follows the same global pointer, so
whichever session switches it last silently changes what the other one is working on. The lock
makes the claim explicit without turning the spec into a locked file:

- **Location**: `<spec-dir>/.spec-locks/<spec-stem>.json`.
- **Fields**: `owner` · `specPath` · `prefix` · `updatedAt` (ms) · `expiresAt` (ms) · `pid` ·
  `host`.
- **Owner resolution**: `--owner` > `NEURON_LOOPER_SESSION` > `OPENCODE_SESSION_ID` >
  `<host>:<pid>`.
- **Commands**: `acquire <spec> [--prefix P] [--owner O] [--ttl S] [--force]` · `release <spec>
  [--owner O] [--force]` · `heartbeat <spec> [--owner O]` · `status [--prefix P] [--json]` ·
  `gc [--prefix P]`. Default lease 1800 s.
- **Conflicts**: another owner's live lock refuses the acquire; the same owner renews; an expired
  lock is taken over without ceremony; `--force` is the deliberate override.
- **Advisory, not enforcement**: the lock never blocks reading or writing a spec, and an absent
  lock is not evidence that two sessions did not edit the same one. `status` / `gc` / `--force`
  are the human escape hatches; an abnormal end is covered by the TTL, not by a promise of zero
  residue.

Entry-pack behaviour on OpenCode:

1. A session that holds a live lock uses that lock's spec **before** considering any pointer.
   A second session moving `.active-spec` cannot move the first session's pack.
2. With no own lock, the normal prefix / pointer resolution runs; when the selected spec is
   locked by **another** live session, the pack is not injected and the diagnosis is
   `spec-locked` with `lockedBy` / `lockSource` (the lock file). The hint names the fix.
3. An expired lock is ignored, so a crashed session cannot hide a spec forever.
4. The cache key includes the session id; an owner hit renews the lock; the session-end hook
   releases the owner's locks. A harness without that hook releases through `release`, or lets
   the TTL lapse.

### Domain-selection contract

The resolution order is:

```
explicit prefix env pin
> the most recent milestone mention in the user turns (skill name or @<prefix>-looper-milestone)
> the session's own subdirectory under the workspace
> the workspace default pointer
> a lone pointer
```

An explicit env pin never falls back. A mention that names no existing project falls through to
the next source. The most recent mention stays in force until a newer milestone mention appears,
so a follow-up turn without a mention keeps the same project; an env pin overrides it. The
mention participates in the per-session cache key, so a new mention cannot reuse the previous
domain's pack.

Read the mention only from a real user turn. An injected entry-pack message is itself a trailing
user message and routinely names other projects' references; counting it as a mention makes the
selection self-referential. Skip messages that begin with the entry-pack marker.

Why this is not optional: the hook is the only per-turn channel, so a silent contract drift
changes which working spec every session sees, and no test in the product repositories can
notice it.
