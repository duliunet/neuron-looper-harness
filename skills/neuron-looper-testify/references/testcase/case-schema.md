# Case fields and verb conventions

> **Read when**: writing or validating case JSON fields.


## Top-level fields

| Field | Required | Meaning |
|---|---|---|
| `name` | ✅ | Human-readable name |
| `domain` | ✅ | Business domain; decides directory and board grouping |
| `level` | ✅ | `unit` / `contract` / `integration` / `e2e` / `nightly` |
| `requires` | ✅ | Required capabilities: `backend`, `target:linux-ssh`, `app:electron`, `db:record` |
| `params` | ⬜ | Case parameters (host, port, account index, key path). **Never hardcode credentials** — use environment variables or file paths |
| `steps` | ✅ | Executed in order; verbs below |
| `asserts` | ✅ | At least one non-`ui` layer assertion |
| `artifacts` | ⬜ | Defaults to `asserts.json` + `screenshots/` |
| `timeoutMs` | ⬜ | Whole-case cap, default 180000 |

## Verb table

| Verb | Parameters | Produces |
|---|---|---|
| `backendReady` | `url?` | — |
| `createRecord` | `name` | `recordId` |
| `attachArtifact` | `name`, `source` | `artifactId`, `artifactDir` |
| `deployAgent` | `os`, `host`, `port`, `user`, `auth`, `keyPath` | `deploy` (RPC response) |
| `waitNodeOnline` | `nodeId?`, `timeoutMs` | `topology` |
| `ssh` | `command`, `timeoutS` | `ssh.stdout` |
| `ui` | `action` (`click` / `fill` / `text` / `visible`), `anchor`, `value?` | `ui.<anchor>` |
| `cleanup` | `recordIds?`, `pids?`, `paths?` | — |

New-verb rule: implementation + this document + at least one case using it, all in one commit.
A project's runner may rename or extend verbs; the runner is the source of truth, and the same
one-commit rule applies to the change.

## Assertion expressions

- `layer` ∈ `ui` / `api` / `sys` / `topo`
- `expr` references the execution context by dot path (e.g. `deploy.Agent.node_id`, `ssh.stdout`,
  `topology.child`)
- `expect` accepts: a literal, `nonEmpty`, `contains:<substring>`, `regex:<pattern>`,
  `os=linux` (topology shorthand)

## Version coordinates

Every run must write one line:

```json
{"app": "<build commit or version>", "backend": "<version>", "target": "<host snapshot>", "startedAt": "...", "durationMs": 12345}
```

A green without coordinates is a green that cannot be reproduced.
