# §5.1–5.5 Close-out: comment, @author, out-of-domain branches, label

> neuron-looper-gitlab reference. **Read when**: playbook step ⑥, before any comment / label / state change
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 5. Close-out: resolution comment + "awaiting verification" label

Runs after the milestone's SHIP verdict **and after the changes are pushed**. Ask
the user whether to write back, and **act only on confirmation**. Two actions in a
fixed order: **comment first, then label** — the label is a signal to the reporter,
and the substance must already be there when it lights up.

### 5.1 Do not close the issue (hard rule)

**The gate chain proves the change works; only the reporter can confirm their problem
is gone.** Closing on our own authority takes that decision away from them. The
correct move is the **awaiting-verification** label, handing the ball back. Close
only when the user explicitly says to (command in §5.5).

### 5.2 Who to @: the issue's **author**, not the assignee

```bash
curl ... "$GL_API/projects/$PROJ/issues/<iid>" | jq -r .author.username
```

| Field | Who it is | @ them? |
|---|---|---|
| `author.username` | **The reporter (who filed it)** | ✔ yes |
| `assignees[].username` | Whoever does the work (usually us) | ✘ that is @-ing yourself |

**Look it up every time; never write a person's name into this skill or fill it from
memory.**

### 5.3 Comment skeleton (every section earns its place; the last is not optional)

| Section | Content | Why it is there |
|---|---|---|
| Opening | `@<author>` + one line: fixed / not reproducible / works as designed | The reporter gets the verdict in the first line |
| Root cause | The real mechanism, with the smallest diagram or code path that shows it | Separates a fix from a patched-over symptom |
| The fix | A before/after table of affected cases — **including the rows that did not change** | Shows blast radius; unchanged rows are evidence of restraint |
| Commits | Repo / branch / commit, one row per repo touched, **flagging any branch not merged to the mainline** | Ties the claim to reviewable artifacts |
| Verification | Which gates ran and what each proved | Separates "it compiles" from "it was verified" |
| **Not verified** | Every gap, why it could not be closed here, and who can close it | **The most important section — see below** |

**The "not verified" section is mandatory and must carry honest content.** If
everything genuinely was verified, say so in one line. **A close-out that lists only
successes reads as a stronger guarantee than the work supports** — and the reporter
signs off on that basis. Typical gaps worth naming: the environment was unavailable
(no hardware, no build toolchain, platform missing), coverage was unit tests rather
than a real run, a branch is not yet merged — each with **what would close it**.
Same discipline as the gates themselves: green states what was measured, never that
the unmeasured part is fine.

**§3.6 applies to this comment too**: cite commits, symbols, and counts — never
real identifiers, names, or customer data pulled from a live system to make the
evidence look stronger. **§3.7 applies as well**: a close-out routinely cites a
related issue in another project — give it a full URL, never a bare `#<number>`.

**Say what you could not read — but only after §3.4 was actually tried.**
**Claiming "I can't read the screenshot" without trying is a fabricated gap**: it
pushes work back onto the reporter that this skill could have done, and makes them
retype what an image already shows. That is worse than not mentioning it.

### 5.3b Out-of-domain repos: isolated branch + @ the owner (the collaboration red line)

A round routinely has to edit **another team's repo** (a backend change needing a
matching frontend edit, a shared model, a protocol schema). **Editing is fine;
pushing to their mainline is not** — a mainline usually feeds a daily build and a
review process they own, and a commit they never saw arrives as an unexplained change.

| Repo | Push to | Why |
|---|---|---|
| In this round's own domain | its normal working branch | We own it and we gated it |
| **Out of domain (someone else's)** | **a dedicated branch off their mainline**, `fix/<slug>-<issue>` | Their mainline; merge policy comes from the owning milestone's `references/gitlab.md` |

> **Merge policy is project-specific**: read it from the owning milestone's
> `references/gitlab.md` before merging. If that reference is absent, ask. Do not
> infer a merge policy from this shared file.

Then **say so where they will see it**: `@owner` beside the branch name in the
close-out comment, stating what remains on their side (review, build verification,
merge — follow the owning milestone's merge policy). **A branch nobody was told about is the same as no fix** — worse, because it
looks handled.

**Resolve the owner; do not guess** (and only after the role check of §4.6 says
this repo is not the user's own):

```bash
# ① members (including inherited)
curl ... "$GL_API/projects/<repo-id>/members/all?per_page=50"
# ② recent committers (who actually maintains it)
curl ... "$GL_API/projects/<repo-id>/repository/commits?ref_name=<mainline>&per_page=30"
```

**★ Key trap: a git identity in the commit history may have no GitLab account.**
Observed: a frontend repo's commits all carried one git identity, yet
**searching GitLab users by that username and by that email both returned nothing** —
an `@xxx` built from `git log` **silently mentions no one**, the notification is lost,
and the comment looks perfectly normal.

So: **cross-check members against committers**, settle it the first time **through
the question panel**, and record the result in the **workspace corpus** per §6 (not
in this skill) so later rounds hit directly. **If the owner cannot be resolved, do
not force an @**: give the branch name and the pending work, and state plainly that
the owner is unconfirmed — an unresolved mention is a silent failure; a stated gap
is not.

A cross-boundary edit is usually also the part this round could **least** verify (no
toolchain, no environment for their stack), so it belongs in §5.3's **"not verified"**
section as well.

### 5.3c Every merge request hangs off an issue

An MR with no issue behind it has no requirement, no reporter to verify, and no place
for the close-out comment of §5.3 — reviewers see a diff without a "why". So, **before
opening any MR** (own repo or out-of-domain branch alike):

1. **Find an issue to link first.** Search the tracker project (from the workspace
   corpus) and the target repo's own issues: open issues whose body or comments
   mention the change, the symptom, the touched module, or a commit on the branch.
   Prefer the issue the work actually came from; read it per §3.3 to confirm it fits.
2. **None fits → create one, assigned to yourself** (the token's user, resolved via
   `GET /user`, never guessed). Compose it per §3.5 (template, title convention,
   labels that exist) and scrub it per §3.6. Body: the problem, the fix in one or two
   lines, how it was verified, what is still unverified.
3. **Link them both ways**: put the issue's full URL (§3.7 — cross-project short refs
   resolve to the wrong project) in the MR description, and once the MR exists, post
   the MR's full URL as a comment on the issue.

Only after this does the MR get opened; its reviewer / assignee follows §5.3b
(resolve the owner, never guess). One issue may carry several MRs across repos —
reuse it rather than opening one issue per MR.

### 5.4 The two commands

**① Post the comment** (`--data-urlencode` is mandatory: the body contains newlines,
`#`, `|`, and CJK — pasted into a URL it gets truncated):

```bash
env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 30 -X POST \
  -H "PRIVATE-TOKEN: $GL_TOKEN" \
  --data-urlencode "body@/path/to/comment.md" \
  "$GL_API/projects/$PROJ/issues/<iid>/notes"
```
> **Write the body to a file first, then `body@file`**: a resolution comment is
> often dozens of lines with tables — inlining it is both hard to escape and hard
> to review.

**①b Attach screenshots to the comment** (the reporter reads pictures faster than
tables; in practice, the first attempt returned 201):

```bash
# upload -> returns {"markdown": "![name](/uploads/<secret>/<file>)"}; paste that markdown into the body
env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 30 \
  -H "PRIVATE-TOKEN: $GL_TOKEN" -F "file=@/path/shot.png;filename=shot.png" \
  "$GL_API/projects/<project-id>/uploads" | python3 -c 'import sys,json;print(json.load(sys.stdin)["markdown"])'
```
Paste the returned `markdown` (relative `/uploads/…`, GitLab expands it on render). For an
absolute clickable link use `<host>` + the returned `full_path` — its shape is version-gated
(§1.7: `/-/project/<id>/uploads/…` since 17.1); never hand-assemble `/<group>/<repo>/uploads/…`.
Draft the body with placeholders, upload, substitute, then POST. The upload belongs
to the **tracker** project (use its id, not the code repo's). A UI change whose
close-out has no screenshot gets asked "what does it look like now".

> **Screenshots from a remote test machine** (real-device smoke, client UI
> re-check): use the project's remote-desktop capture tool, then go through the
> uploads above. For capture timing and verification, read the project's
> `references/<system>.local.md` — a success toast lives only a few seconds, so
> capture several and pick afterwards; do not draft the body first.

**② Apply the awaiting-verification label** (additive; existing labels survive):

```bash
env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 20 -X PUT \
  -H "PRIVATE-TOKEN: $GL_TOKEN" \
  --data-urlencode "add_labels=<this project's awaiting-verification label>" \
  "$GL_API/projects/$PROJ/issues/<iid>"
```
**Use `add_labels`, not `labels=`** — the latter **replaces the whole set** and wipes
labels the reporter applied (`BUG` and friends).

### 5.5 Resolve the label string first; never write it blind

```bash
curl ... "$GL_API/projects/$PROJ/labels?search=<label>" | jq -r '.[].name'
```

**GitLab silently creates an unknown label instead of erroring.** A typo therefore
does not fail — it mints a lookalike twin, and the issue **stops appearing in the
reporter's filter**. That is the hardest class of failure to notice. Observed: one
project carried four near-identical labels side by side, so intuition is not enough.
**If the intended label is absent, stop and ask** — never invent one.
When the project legitimately has *no* label vocabulary yet, seed it from the
organization's established source project per §3.5.4 — with the user confirming
which project is that source.

**Closing the issue** (only on an explicit user request):

```bash
env -u http_proxy -u https_proxy -u all_proxy curl -sk -m 20 -X PUT \
  -H "PRIVATE-TOKEN: $GL_TOKEN" \
  "$GL_API/projects/$PROJ/issues/<iid>?state_event=close"
```

---
