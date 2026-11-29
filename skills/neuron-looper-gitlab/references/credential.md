# §1 Credential, host and connectivity

> neuron-looper-gitlab reference. **Read when**: playbook step ① (every invocation) — token lookup, host derivation, call template, self-check
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 1. Credential: Personal Access Token

### 1.1 Why it must be a token (the most common entry misconception)

```
SSH key  ──→  git transport (clone / pull / push)      ✔ works
         ──→  REST API (issues / MRs / notes)          ✘ not a thing

PAT      ──→  REST API                                  ✔ the only path
```

"My GitLab key" usually means "the GitLab access I configured". **Confirm which
credential is meant** rather than assuming it can drive the API.

### 1.2 Where to look (in priority order)

```
① a project-local env file    ← ★CHECK HERE FIRST★  <repo>/.vscode/.env, .env, .env.local
② environment variable GITLAB_TOKEN
③ ~/.config/gitlab/token      ← persistent location, mode 600
④ none of the above → stop and guide the user through §1.5
```

**① must be checked first, and not only under the name `GITLAB_TOKEN`.** Projects
name the key differently (`GITLAB_TOKEN` / `GITLAB_KEY` / `GL_TOKEN` / `CI_JOB_TOKEN`…).
**Recognize it by "contains GITLAB/GL and looks like a credential", not by a
remembered name.** Skipping this step reports "no token" while the credential sits
in the repo, and makes the user configure one for nothing.

Read it like this (**never echo the token value into the conversation or a log** —
print key names only):

```bash
# locate a project-local env file; print key names only
for e in .vscode/.env .env .env.local; do
  [ -f "$e" ] && echo "found $e:" && sed -E 's/=.*/=<redacted>/' "$e"
done
# load and resolve (set -a exports the assignments)
set -a; . .vscode/.env 2>/dev/null; set +a
GL_TOKEN="${GITLAB_TOKEN:-${GITLAB_KEY:-$(cat ~/.config/gitlab/token 2>/dev/null)}}"
[ -z "$GL_TOKEN" ] && echo "NO_TOKEN"
```

### 1.3 Where the GitLab host comes from (don't ask, don't hardcode)

**Derive it from the repo remote** — the remote host *is* the GitLab host:

```
ssh://git@<host>:<ssh-port>/<group>/<repo>.git  →  API root = https://<host>:<https-port>/api/v4
```

On self-hosted instances the **SSH and HTTPS ports usually differ** (separate
container mappings), so the SSH port must never be pasted into the API URL.
To get the HTTPS port: ① read it from an http(s) remote or a CI config in the repo,
or ② ask the user once and record it in the workspace corpus per §6.

### 1.4 Call template (all three switches are required)

```bash
env -u http_proxy -u https_proxy -u all_proxy \
  curl -sk -m 20 -H "PRIVATE-TOKEN: $GL_TOKEN" "$GL_API/..."
```

| Switch | Why it is mandatory |
|---|---|
| `env -u http_proxy -u https_proxy -u all_proxy` | Self-hosted GitLab is usually reachable directly/internally; an internet proxy in the environment swallows the request (timeout or 5xx). The global convention also requires stripping proxies for local requests |
| `-k` | Self-hosted instances commonly use **self-signed certificates**; without it TLS fails outright. Try without first, add on failure, and record the result |
| `-m 20` | Self-hosted instances occasionally respond slowly; with no timeout the round hangs |

### 1.5 When the token is missing (fill in the real host, then tell the user)

> A GitLab Personal Access Token is needed to read issues (an SSH key only does
> clone/push and cannot). Create one at
> `<gitlab-address>/-/user_settings/personal_access_tokens` with the `api` or
> `read_api` scope, then:
> ```
> mkdir -p ~/.config/gitlab && echo '<paste token>' > ~/.config/gitlab/token && chmod 600 ~/.config/gitlab/token
> ```

### 1.6 Connectivity self-check (run on entry; three-way read)

```bash
env -u http_proxy -u https_proxy -u all_proxy \
  curl -sk -m 10 -o /dev/null -w "%{http_code}\n" \
  -H "PRIVATE-TOKEN: $GL_TOKEN" "$GL_API/user"
```

| Code | Meaning | Action |
|---|---|---|
| `200` | Token valid | Continue to §2 |
| `401` | Token invalid/expired | Have the user recreate it per §1.5. **Do not retry** — retrying cannot change a credential |
| `000` | Unreachable | Check in order: proxy not fully stripped → wrong port (§1.3) → instance not running |

### 1.7 ★ Version probe before the first write (once per session)

GitLab changes API response shapes and link formats between releases; a call shape
remembered from another instance or an older release silently produces broken output
(a link that 404s, a missing field). **Before the first write of a session** (issue,
note, label, upload, MR), read the instance version and reconcile it with the recorded one:

```bash
env -u http_proxy -u https_proxy -u all_proxy \
  curl -sk -m 10 -H "PRIVATE-TOKEN: $GL_TOKEN" "$GL_API/version"   # {"version":"x.y.z",...}
```

1. Compare with the `GitLab 实例版本` row of the owning milestone's `gitlab.md` (Appendix W).
2. **Absent or different** → update that row (version + date measured) in every milestone
   `gitlab.md` that points at the same host, and re-check the version gates below against
   the calls you are about to make. Same → proceed.
3. When unsure about a call shape on this version, read the endpoint's **History** notes in
   the official API docs for that version, not memory — then distil any new generic trap
   into the table below.

| Gate | Behaviour | Consequence |
|---|---|---|
| ≥ 17.1 | upload `full_path` = `/-/project/<id>/uploads/<secret>/<file>` | an absolute link hand-built as `/<group>/<repo>/uploads/…` 404s; use the returned `markdown` (relative, auto-expanded) in bodies, or `<host>` + `full_path` for a clickable link |
| ≥ 17.3 | upload response carries `id` | download-by-id (§3.4) needs this |
| ≥ 17.4 | `GET /projects/:id/uploads/:secret/:filename` exists | older instances: list uploads and fetch by `id` |

Reading needs no probe; a failed read on an unexpected shape is the cue to run it anyway.
