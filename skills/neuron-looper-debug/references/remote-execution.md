# neuron-looper-debug — moved from SKILL.md (§1, §2, §3)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 1. Remote execution context — extend the existing test plan card

```markdown
### Remote execution context (run <id>)
- Question / cell: <what this probe decides; expected result and falsifier>
- Target: <device identity + current node id + OS/architecture + version>
- Topology: <controller → parent/case → worker; which process owns the interface>
- Channel: <discovered tool and schema / verified RPC / existing terminal / desktop>
- Preconditions: <binary hash, flags, actual listener, auth mode, session, data readiness>
- Scope: <read-only or authorized writes; owned paths, ports, PIDs and tasks>
- Budget / evidence: <inherit testify card; run directory and screenshot schedule>
- Consequence: <which file + symbol would change for each outcome, or diagnosis only>
- Cleanup / restoration: <owned resources; original state and verification>
```

Store this beside the existing card, not in a second spec. Mark identity and
capability facts as live, stored or unverified; a stored host alias is a discovery
hint, not a durable routing id. Missing authorization narrows the run to read-only.

## 2. Execute through existing capabilities

- **Discover before calling.** Inspect the live tool list and schema, target
  topology and runtime method availability. Local source describes a candidate
  contract; it does not prove the deployed version exposes it.
- **Use the existing channel ladder**: exposed MCP tool, then direct HTTP RPC,
  then commands over an existing remote channel, then a local one-off script only
  if no suitable capability exists. An existing MCP client is a transport adapter,
  not permission to reimplement the underlying RPC or desktop action.
- **Match the channel to the job**: bounded commands for structured observations,
  PTY for sustained interactive diagnosis, desktop tools for visible user actions.
  No SSH installation is required merely because local shell access is absent.
- **Verify the real endpoint**: inspect the process, launch flags, owning PID and
  actual listener before choosing an HTTP port. One refused guessed port disproves
  that route only, not the product or the remote machine's testability.
- **Separate transport, method and effect**: decode protocol errors and the RPC
  envelope, then verify the target-side state or event. HTTP success, a submitted
  task, an existing process or an action acknowledgement alone is insufficient.
- **Handle ambiguity without replay**: a timeout can follow successful execution.
  Inspect this run's task, PID, result file or action receipt before retrying a write.
- **Keep boundaries intact**: internal workers stay behind their owning parent;
  a different transport must not bypass routing, authorization or input-safety gates.

### Windows one-shot evidence

- A client that keeps per-call state in a fixed temp file cannot run concurrently;
  an empty result from overlapping calls is a client collision, not proof the
  command did not run. Serialize calls.
- Send complex PowerShell as `-NoProfile -EncodedCommand <base64 of the UTF-16LE
  script, LF line endings>`; never nest quotes inside `-Command "…"`.
- PowerShell over a remote channel can wrap output in CLIXML noise: prefer native
  cmd commands (`dir`, `findstr`, `sc query`, `type`), or write the result to a
  file and `type` it back.
- Pass a neutral working directory such as `C:\Windows`; some application
  directories make the call return empty or an exec error unrelated to the command.
- A command channel running as SYSTEM sees the service PATH, not the signed-in
  user's: check an install by absolute path or the user's configuration, not `where`.
- Identify a node by a stable tag plus LAN IP from the full topology, never by
  hostname (hostnames repeat); a by-host lookup may return one match or null.
- Tool names, paths and hosts behind these rules belong in the project's
  `<inst>/references/<system>.local.md`.

## 3. Isolation, observation and stopping

- Production is a transport and observation surface by default. Test artifacts use
  independent directories, identities and ports; never overwrite a shared binary,
  modify real evidence, change security settings or restart a shared service implicitly.
- A desktop requires the correct interactive session, fresh screenshots and an
  available human-use window. Command access does not prove desktop access.
  Human activity or a safety pause means yield, not use another input mechanism.
- Follow testify's screenshot schedule for every visible-surface cell and its
  external progress checks and budget for long tasks. Logs do not replace screenshots.
- A failed prerequisite is `INVALID`; an unavailable observation is `NOT RUN`.
  A product `FAIL` requires a valid run against an agreed expectation. Do not add
  a competing verdict vocabulary or mark unobserved remote behavior as reasoned PASS.
- Follow testify's invalid-run stop rule. Three probes of the same kind without new
  information stop that probe family; report the missing evidence and the next fork.
  A calling harness's diagnosis cap still applies; changing channels does not reset it.
- Reuse passed drivers and fixtures. A missing exposed capability becomes a routed
  testability or contract finding, not a permanently hidden workaround.
