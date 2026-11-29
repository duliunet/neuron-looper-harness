# §2 Deriving the GitLab project from a directory

> neuron-looper-gitlab reference. **Read when**: playbook step ② — and whenever an API call returns 404
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 2. Deriving the GitLab project from a directory

### 2.1 The core move: resolve each sub-repo's remote

A workspace is often an **aggregate directory** — the parent may not be a git repo
at all, with several independent repos beneath it. So check the parent first, then
scan each subdirectory:

```bash
cd <project directory>
git rev-parse --show-toplevel 2>/dev/null   # parent itself a repo? then single-repo mode
for d in */; do
  r=$(git -C "$d" remote get-url origin 2>/dev/null)
  [ -n "$r" ] && printf "%-24s %s\n" "$d" "$r"
done
```

### 2.2 URL → project path → API path

```
ssh://git@<host>:<port>/<group>/<repo>.git
                        └─ project path ─┘
                            group/repo
                              ↓ URL-encode (/ → %2F)
                 /api/v4/projects/<group>%2F<repo>/issues
```

**`%2F` encoding is mandatory**: a literal `/` is parsed as a route separator and
returns a reliable 404. Groups can be nested (`a/b/c`) — encode every `/`.

### 2.3 Which remotes to exclude

Only remotes pointing at **that GitLab host** are GitLab projects. A workspace
routinely mixes in others: bare git repos (a `.git` directory on a NAS or server),
GitHub mirrors, local-path remotes. **Bare repos have no issue system** — skip them
and say so in the report ("N sub-repos are not on GitLab, skipped"). The test is
**host + port**, not whether the name looks familiar.

### 2.4 Reading a 404 correctly (high-frequency misdiagnosis)

A `404 Project Not Found` on an authenticated request **does not necessarily mean a
malformed path**: GitLab also returns 404 for *no permission*, to stop probing for
the existence of private projects.

| `/user` | Project | Read it as |
|---|---|---|
| 200 | 404 | Most likely **the token lacks access to that project**, not a typo in the path |
| 200 | 200 | Normal |
| 401 | — | Fix the token first (§1.6) |

Misreading it as "wrong path" leads to endlessly re-spelling the URL and never
fixing it — so investigate permissions first.

---
