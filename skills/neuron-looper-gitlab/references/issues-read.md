# §3.1–3.4 Pulling and reading issues

> neuron-looper-gitlab reference. **Read when**: playbook steps ③–⑤ — listing, fetching one issue, and before claiming any attachment is unreadable
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 3. Pulling issues

### 3.1 Single repo

```bash
env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 20 \
  -H "PRIVATE-TOKEN: $GL_TOKEN" \
  "$GL_API/projects/$PROJ/issues?state=opened&per_page=50&order_by=updated_at"
```

`$PROJ` is the encoded project path from §2.2. Extract `iid / title / labels /
updated_at` into a table before reporting — **never dump raw JSON at the user**.

### 3.2 Cross-repo aggregation (preferred — users normally want "what work is open")

Query each GitLab sub-repo found in §2.1, then present one table:

| # | Repo | Issue | Title | Labels | Updated |
|---|---|---|---|---|---|

**Concurrency discipline**: with a dozen or so sub-repos, **serial is fine**. Do not
introduce background parallelism to save a few seconds — failures here (permissions,
timeouts) are exactly the ones that must be attributable per repo.

### 3.3 Fetching one issue in full (only after it is chosen)

```bash
curl ... "$GL_API/projects/$PROJ/issues/<iid>"          # body is in .description
curl ... "$GL_API/projects/$PROJ/issues/<iid>/notes"    # discussion
```

**Both are required**: the operative terms are often pinned in a **comment** rather
than the body — the body is the first idea, and a comment frequently overturns it.
Reading only the body means working to superseded terms.
**If the body or comments carry screenshots/attachments, fetch and actually read
them per §3.4** — requirement issues keep their real constraints in the images
(what the screen looks like, which field, what wording), with the prose reduced to
a single line.

---

### 3.4 ★ Reading issue screenshots and attachments (they ARE retrievable)

> **Case law (hit twice in a row).** Two separate sessions each wrote
> that "the API cannot fetch screenshots, they need a browser session", and on that
> basis asked the reporter, in the close-out comment, to **retype what the images
> showed**. Review found both had tried **only the `/uploads/<secret>/` web path
> from the markdown** and collapsed a 302 into a conclusion. The API endpoint
> **worked on the first attempt**.
> **Lesson: between "one route failed" and "this is unobtainable" lie all the routes
> not yet tried.** When the conclusion would **create work for someone else**, it
> needs *more* evidence than an ordinary finding, not less.

Images in an issue body are written `![x](/uploads/<32-hex-secret>/<filename>)`.
**Curling that web path returns 302 to a login page** — but that proves only that
**the web route** needs a session, **not that the file is unreachable**. GitLab
exposes token-authenticated endpoints for the same file:

```bash
# ① extract every attachment (secret + filename) from the body
curl ... "$GL_API/projects/$PROJ/issues/<iid>" \
| python3 -c 'import sys,json,re
b=json.load(sys.stdin)["description"]
for s,f in re.findall(r"/uploads/([0-9a-f]{32})/([^)\s\"]+)", b): print(s,f)'

# ② download by secret (★this endpoint accepts PRIVATE-TOKEN★)
curl ... -o shot.png "$GL_API/projects/<project-id>/uploads/<secret>/<filename>"
```

Then **actually look at the image** before diagnosing. In practice the screenshots
carry the reporter's own red-box annotations (concrete values, field names,
timestamps) — precisely what the prose omits and the diagnosis needs most.

**Both API routes work — use either** (both routes work on a standard instance):

| Path | Auth | Result |
|---|---|---|
| `/<group>/<repo>/uploads/<secret>/<file>` **(web route)** | browser session | **302 to login** ← do not conclude here |
| `/-/project/<id>/uploads/<secret>/<file>` (rendered link, ≥ 17.1) | browser session | swap `/-/project/` for `/api/v4/projects/` to get the API route |
| `/api/v4/projects/<id>/uploads/<secret>/<file>` (≥ 17.4) | `PRIVATE-TOKEN` | **200, the file** |
| `/api/v4/projects/<id>/uploads/<upload_id>` (id ≥ 17.3) | `PRIVATE-TOKEN` | **200, the file** |

**Test: a 302 does not mean "unobtainable", only "this route wants a session".**
Try both API routes before claiming anything is unreadable.

**When no link can be extracted from the body** (the image was edited out, lives only
in a comment, or the markdown is malformed), **work backwards from the listing
endpoint by timestamp**:

```bash
curl ... "$GL_API/projects/<project-id>/uploads"   # id / filename / size / uploader / created_at
```

Match `created_at` against the issue's `updated_at` (or a comment's timestamp) to
identify the right file, then download it by `id` using the third row above.
**In practice, this is the effective route when the requirement image was added to the
description later** — the upload time equals the moment the description was edited.

---
