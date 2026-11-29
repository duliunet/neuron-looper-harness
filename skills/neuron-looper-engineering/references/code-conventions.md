# Code conventions — matching a strong house dialect

> `neuron-looper-engineering` reference. **Read when**: implementing or reviewing code in a repository built on a request/response microservice framework, or in any single-owner codebase with a strong dialect. The same shapes are a useful reference when no framework is involved.

**Why this exists**: agents drift into a second dialect — a different return shape, a different error text, a second comment format — and the codebase ends up unreadable. When a house dialect exists it wins over general language style. Read the nearest canonical example before writing, and make new code look like the majority, not like the drift.

## 1. Shape of a request handler

```go
// * module -> action -> one-line description */
func (s *Service) Action(param string, msg *Message) (code int, data any) {
    runtime := s.Driver.Runtime
    link := s.Driver.Link
    runtime.Lifecycle(func() {
        if !s.IsStarted() {
            panic("Interface -> Banned")
        }
        switch c, d := runtime.Load(path); c {
        case codes.Success:
            ...
        default:
            panic(fmt.Errorf("Action[Load] -> %v", d))
        }
        code, data = codes.Success, result
        link.Reply(codes.Payload, []any{code, data}, msg)
    }, func(err any) {
        link.Reply(codes.Terminal, err, msg)
    })
    return
}
```

- **Receiver**: boot-time checks hang on the driver; everything else on the service receiver. Unexported methods only — callers never see them.
- **Receiver locals**: pull the runtime and link objects on the first lines; do not reach for globals.
- **Failure inside the lifecycle wrapper** is a `panic` with a wrapped error; the error callback replies a terminal frame. Do not hand-thread early returns through five layers.
- **Dispatch on codes** with `switch code, data := runtime.X(); code { case codes.Success: … default: … }`.
- **Background work** runs through the runtime's lifecycle wrapper; cancellable work uses its killer plus a defer.
- Different projects name these objects differently (`runtime`, `link`, `codes`, `Message`); map the names, keep the shape.

## 2. Return convention

| Kind of function | Returns |
|---|---|
| Anything with side effects or that a caller `switch`es on (disk, network, RPC, state) | `(code int, data any)` with the project's shared codes |
| Pure parse / validate / compute with no writes (read-only inspection counts as pure) | plain values, `(T, bool)` or `(T, error)` |

Do not convert one call chain back and forth between the two. A helper returning `(value, error)` with a `Func[Step] -> …` text, wrapped again by its caller, is two dialects in one chain.

## 3. Error text, log anchors, codes

- **Error text** = `Func[Step] -> detail`: `fmt.Errorf("FileStream[Open] -> %v", err)`. Not `"open: %v"`, not lowercase language style, not a bare `"[Step] -> …"` a caller must prefix.
- **Log anchor** = the same `Func[Step]` string, one anchor per distinct outcome. Never one anchor for two causes.
- **Codes come from shared constants** (`Success`, `FileError`, `RequestError`, …). Before inventing a meaning for an existing code, grep how it is already used.

## 4. Reuse the framework before the standard library

- Check the runtime's path / file / serialization / time / exec / shared-state helpers first; going around one needs a comment with the reason and, for a defect, a debt line in the in-flight spec.
- Known framework traps are project knowledge: read the notes before using a helper as a guard.
- A raw mutex or atomic is fine when the shared container cannot provide the needed atomicity (e.g. check-then-write across several keys) — say which.

## 5. Naming

- Follow the codebase's casing (`Id` vs `ID`); do not mix within a module. Acronym composites keep their caps; do not coin abbreviations — name the thing.
- Exported RPC methods are PascalCase verbs that read as a call on the router; unexported helpers are `<module><Verb>` so a file's helpers sort together.
- Types shared across files go to the shared model file with a header comment and a comment on every field; repeated string values become constants.
- File-local constants are grouped in one block, each with a trailing comment.

## 6. Comments

- **Section banners** in the project's fixed order (e.g. `[ DEFINE ]`, `[ SERVICE ]`, `[ INNER INTERFACE ]`, `[ RPC INTERFACE ]`, `[ TASK INTERFACE ]`).
- **Function header**: one line `// * module -> action -> description */`; parameters, when needed, in a `/* param -> description */` block.
- **Inline**: `// step -> sub-step` before each block.
- **Say why, briefly.** A long rationale belongs in the architecture note, with the comment pointing there.
- **No provenance tags in code**: no spec dates, slice ids, finding ids. They rot silently; provenance goes in the commit message and the spec ledger.
- Compact: no blank lines between blocks inside a function.

## 6b. Command-line text is English

- Everything a terminal user reads — flag help, prompts, warnings, refusals on stdout / stderr — is English, in the same `[Name] -> description` / `Func[Step] -> detail` shapes. The project's other output language stays in comments and the version log.

## 7. Tests must not reshape production code

- Prefer testing a pure function with explicit parameters over adding a seam.
- Do not add a function parameter whose only second caller is the test — pass the value, or test through a temporary directory.
- A package-level `var` that tests mutate (limits, timeouts) is a last resort; mark it `// test-tunable` and never write it from production code.

## Review checklist (add to every round's diff review)

- [ ] Handlers follow §1 (receiver locals, lifecycle wrapper, panic + terminal frame, code switch)
- [ ] Side-effecting helpers return `(code, data)`; no mixed chain (§2)
- [ ] Every new error text / log anchor is `Func[Step] -> …`, one anchor per cause (§3)
- [ ] Every standard-library call that has a framework equivalent is replaced or commented (§4)
- [ ] Names follow the existing casing and helper pattern; shared types / strings in the shared model (§5)
- [ ] No spec / slice / finding ids in comments; long rationale moved to the note (§6)
- [ ] Flag help and command-line output are English (§6b)
- [ ] No production parameter or global that exists only for a test (§7)
