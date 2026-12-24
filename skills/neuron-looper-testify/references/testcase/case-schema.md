# Case fields and verb conventions

> **Read when**: writing or validating case JSON fields.


## Top-level fields

| Field | Required | Meaning |
|---|---|---|
| `name` | ✅ | Human-readable name |
| `id` | ⬜ | Stable case ID, default filename minus the final `.json` |
| `status` | ✅ | `draft` / `trusted` / `quarantined` / `retired` per [lifecycle.md](lifecycle.md) |
| `domain` | ✅ | Business domain; decides directory and board grouping |
| `level` | ✅ | `unit` / `contract` / `integration` / `e2e` / `nightly` |
| `requires` | ✅ | Required capabilities: `backend`, `target:linux-ssh`, `app:electron`, `db:record` |
| `params` | ⬜ | Case parameters (host, port, account index, key path). **Never hardcode credentials** — use environment variables or file paths |
| `steps` | ✅ | Executed in order; verbs below |
| `asserts` | ✅ | At least one non-`ui` layer assertion |
| `artifacts` | ⬜ | Additional evidence requested from project tooling, such as screenshots |
| `metrics` | ⬜ | Object of extra numeric values to compare across runs |
| `timeoutMs` | ⬜ | Whole-case cap, default 180000 |

## Generic runner verbs

| Verb | Parameters | Produces |
|---|---|---|
| `http` | `url`, optional `method` (GET by default), `headers`, `json` or `body` | `status`, `body`, parsed `json` when available |
| `rpc` | POST to `url` with `json` or JSON-RPC `method` and optional `params` | Same as `http` |
| `sqlite` | Existing `path`, read-only `query` | `rows` indexed from zero, then by column name |
| `shell`, `ssh` | Local Bash `command` | `stdout`, `stderr`, `returncode` (nonzero fails) |
| `ui` | Requires a separate UI driver | Skipped, UI assertions have `pass: null` |

Use `timeoutS` for a step limit. Each verb holds its last result. An optional unique step
`id` without dots preserves a result under another name. Verb names are reserved.
`params` describes inputs. Supply values through the environment or `--param K=V`.
Use `$VAR` or `${VAR}` in step inputs and expectations. Bash expands command text.

## Example project extensions

These steps require project implementations. The generic runner rejects unknown verbs at execution.

| Verb | Parameters | Produces |
|---|---|---|
| `backendReady` | `url?` | — |
| `createRecord` | `name` | `recordId` |
| `attachArtifact` | `name`, `source` | `artifactId`, `artifactDir` |
| `deployAgent` | `os`, `host`, `port`, `user`, `auth`, `keyPath` | `deploy` (RPC response) |
| `waitNodeOnline` | `nodeId?`, `timeoutMs` | `topology` |
| `ui` | `action` (`click` / `fill` / `text` / `visible`), `anchor`, `value?` | `ui.<anchor>` |
| `cleanup` | `recordIds?`, `pids?`, `paths?` | — |

New-verb rule: implementation + this document + at least one case using it, all in one commit.
A project's runner may rename or extend verbs; the runner is the source of truth, and the same
one-commit rule applies to the change.

## Assertion expressions

- `layer` ∈ `ui` / `api` / `sys` / `topo`
- `expr` references the execution context by dot path (e.g. `deploy.Agent.node_id`, `ssh.stdout`,
  `topology.child`)
- `expect` accepts a literal, `nonEmpty`, `contains:<substring>`, `regex:<pattern>`,
  `>=N`, `>N`, `<=N` or `<N`. Missing fields fail even when expecting `null`.
  Topology shorthand such as `os=linux` needs a project extension to mean anything beyond equality.

## Version coordinates

The generic [runner](case-method.md#3-runner-contract) records `version`, `timestamp` and
`durationMs` in `snapshot.json`. For a multi-component run, record the additional backend
and target coordinates alongside the evidence.

```json
{"app": "<build commit or version>", "backend": "<version>", "target": "<host snapshot>", "startedAt": "...", "durationMs": 12345}
```

A green without coordinates is a green that cannot be reproduced.
