# §3.5–3.7 Writing issues: templates, labels, confidentiality, cross-project references

> neuron-looper-gitlab reference. **Read when**: before composing or posting any issue body or comment
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

### 3.5 ★ Issue templates and label vocabulary (discover them; never invent them)

**Before writing any issue, resolve the project's conventions from the project
itself.** Both live in discoverable places, and both fail silently when guessed.

#### 3.5.1 Templates are files in the repository, not a UI setting

They live at `.gitlab/issue_templates/*.md` in the project that owns the issues.
The dropdown in the New Issue form is just a rendering of that directory.

```bash
# ★ list them — recursive, NOT a single path probe
curl ... "$GL_API/projects/<id>/repository/tree?recursive=true&per_page=100"
# read one
curl ... "$GL_API/projects/<id>/repository/files/.gitlab%2Fissue_templates%2F<name>.md/raw?ref=<branch>"
```

> **★ Trap (observed in practice).** Probing `tree?path=.gitlab` alone
> returned empty, and that was taken as "this project has no templates". It has four.
> **An empty result from one path query is not proof of absence** — confirm with
> `recursive=true` before concluding. Same shape as §3.4's 302: one route's silence
> characterizes the route, never the resource.

A common set is `bug_report` / `feature_request` / `improvement` /
`documentation_update`, but **read the actual names**; teams rename and add.

#### 3.5.2 Pick the template from the label, not from intuition

The template and the label are two views of the same classification, and a reader
filtering by `BUG` expects that issue to carry reproduction steps. Match them:

| Label | Template | What the body must actually contain |
|---|---|---|
| a bug label | `bug_report` | reproduction steps / expected / actual — **all three filled** |
| a requirement label | `feature_request` | overview / background / requirements / expected effect |
| a docs label | `documentation_update` | what changes and what it reads like afterwards |
| an improvement label | `improvement` | pain point / goal / measures / impact analysis |

**Fill every section the template defines.** A template section left as its
placeholder text (literally the template's own "step 1 / requirement 1" filler) is worse than
absent — it looks answered.
When a section genuinely does not apply (no logs because the reporter gave none),
**say that explicitly and why** — same discipline as §5.3's "not verified" section.

#### 3.5.3 Title convention — read it off existing issues

Projects usually carry an unwritten title shape. **Sample 20+ existing titles and
infer it** rather than asking or inventing. A very common form is a bracketed
module prefix plus a specific subject:

```
【<module or direction>】<specific subject>
```

The module prefix is normally **not a fixed enum** — authors coin one that fits.
The binding part is the shape, so a new issue sorts and filters with the rest.

#### 3.5.4 Seeding conventions into a project that has none

When the target project has zero labels and zero templates while a sibling project
in the organization is the established source, **copy from the sibling verbatim** —
after confirming with the user which project is the source of truth.

```bash
# labels: copy name AND color from the source project
curl ... "$GL_API/projects/<source>/labels?per_page=100"
curl ... -X POST -H "Content-Type: application/json" \
     -d '{"name":"<name>","color":"<color>"}' "$GL_API/projects/<target>/labels"

# templates: an EMPTY target repo needs a create-branch-and-files commit
curl ... -X POST -H "Content-Type: application/json" \
     -d '{"branch":"main","commit_message":"...","actions":[{"action":"create","file_path":".gitlab/issue_templates/bug_report.md","content":"..."}]}' \
     "$GL_API/projects/<target>/repository/commits"
```

Two things that bite here:

- **Copy colors exactly, including ones that look wrong.** Duplicated colors across
  labels are normal in real projects and are not typos to "fix" — silently changing
  them breaks the visual habits of everyone reading the board.
- **An empty repo** (`"empty_repo": true` on the project) has no base commit, so file
  endpoints that require one fail. The commits endpoint above creates the branch and
  the files in a single call.

#### 3.5.5 A PUT that returns an empty body may still have failed

Updating an issue description occasionally returns an empty response. **Judge by
`-w "%{http_code}"`, not by whether JSON came back**, and re-read the issue to
confirm before reporting success. Retrying a PUT is safe (idempotent).

---

### 3.6 ★ Never put real-data findings into an issue body (confidentiality)

**A tracker is a wider audience than a repo.** Issues get read by people outside the
engineering team, exported, pasted into chats, and screenshotted into slide decks.
Anything written there has effectively left the codebase's access controls.

**The test — one line, applied to every fact before it goes in an issue:**

> **Is this value already in the committed code (source, fixtures, committed test
> cases)? If not, it does not belong in an issue.**

Committed test fixtures are already reviewed, already shareable, already scrubbed.
Anything that exists *only* in a live database, a customer's data, or an ad-hoc
probe has passed **no such review** — and a measurement round produces exactly that
kind of value in bulk.

**What this catches in practice** (all of these are natural to write and all are
leaks):

| Do not write | Write instead |
|---|---|
| Real identifiers — DB/case/tenant ids, record keys | omit entirely, or "a real production dataset" |
| Real people — names, handles, accounts, nicknames, phone numbers | the *shape*: "a display name", "an account identifier" |
| Verbatim strings from customer data | describe the pattern, quote nothing |
| Concrete file paths into live data or customer material | the module/dir, or "internal `runs/` records" |
| Domain specifics that identify the case or client | drop the qualifier; the number rarely needs it |

**Keep the numbers, drop the identities.** Measurements are what make an issue
decidable, and they survive scrubbing intact: "4646 peers, 88 carry the account
field (1.9%)" is fully load-bearing with no identity attached. Same for
"one nickname is shared by 101 distinct peers" — the *shape* of the collision is the
finding; **which** nickname never was.

**Where the detail belongs**: internal probe records and the spec, referenced by
name ("see the internal `runs/` records") rather than reproduced. Someone with repo
access can open them; the tracker does not become a second copy.

**Scrub before posting, and re-read after.** Grep your draft for identifier-shaped
strings (id patterns, names, handles) before the POST. If something already shipped,
edit it out and **re-read the issue to confirm** (§3.5.5) — a 200 is not proof the
body changed.

> **★ Case law.** A batch of issues written from a measurement round
> carried, unremarked: a production case-database id, real people's names, real
> account identifiers, and verbatim nicknames from a customer's seized-device data —
> all pulled from probe records that were never meant to leave the repo. Nothing
> about writing them felt like disclosure; they were simply the evidence that made
> the findings credible. **The scrubbed versions lost no argumentative force** — the
> counts and ratios carried the entire case, and every identity was decoration.
> *Test*: if removing an identifier does not weaken the point, it was never
> supporting the point — so it should not have been there.

---

### 3.7 ★ Cross-project references need a full URL — a bare `#123` silently retargets

**GitLab resolves `#<number>` against the project the text lives in.** Write
`#191` in an issue in project A while meaning project B's #191, and it renders as
a perfectly normal, perfectly wrong link — to whatever A's own #191 happens to be.
There is no error and no broken-link styling; the reference simply points somewhere
else, and only a reader who clicks discovers it.

This bites hardest in exactly the issues where it matters most: **a new requirement
written by citing a sibling product's issues as the design reference.** Those
citations carry the entire justification, and every one of them is cross-project.

| Form | Renders as | Use it? |
|---|---|---|
| `#191` | a reference to **this** project's #191 | ✘ never for another project |
| `group/project#191` | native cross-project badge | ✔ inside GitLab only |
| `[<project> #191 <title>](https://<host>/<group>/<project>/-/issues/191)` | a normal link, with the title visible | ✔ **default** |

**Prefer the full URL over the native `group/project#191` badge.** The badge only
resolves inside a GitLab page; the URL still works when the text is pasted into
chat, a document, an email, or a slide — which is where requirement issues actually
get discussed. **Put the referenced issue's title in the link text**, so a reader
learns what it points at without clicking, and so a later reader can still identify
the target if the link ever rots.

**Resolve the URL from the API, never by hand-assembling it** — `web_url` is
returned on every issue object:

```bash
curl ... "$GL_API/projects/<source-project-id>/issues/<iid>" | python3 -c 'import sys,json
d=json.load(sys.stdin); print(d["iid"], d["title"]); print(d["web_url"])'
```

**Verification trap.** Grepping the posted body for `#\d+` to prove the fix landed
**reports false positives**: the link *text* `[<project> #191](…)` legitimately
contains `#191`. Do not "fix" those. Check each hit's context instead — a `#` inside `[...]`
of a markdown link is inert, because GitLab does not resolve references in link text:

```bash
python3 -c 'import re,sys
b=sys.stdin.read()
for m in re.finditer(r"#\d+", b):
    print(repr(b[max(0,m.start()-25):m.end()+55]))'
```

> **★ Case law.** Three new requirement issues filed in one tracker
> cited a sibling product's issues as their UI reference, written as bare `#<n>`.
> Both numbers also existed in the *target* tracker, pointing at unrelated issues
> from another module — so every citation rendered as a valid link to the wrong
> thing, and the assignee would have opened them and found nothing explaining the
> requirement. Caught by the user on review, not by any check in this skill.
> *Test*: **every `#<number>` in a draft must be answered with "which project?"**
> If the answer is not the project the issue is being filed in, it needs a URL.

---

### 3.8 ★ Verification-round issues: one audit issue + N module test issues

When a batch of development work lands and someone must verify it, two issue archetypes carry the round. They sit on **orthogonal axes** and must reference each other; filing them as one kind, or at slice granularity, produces duplicate and leaky coverage.

| Archetype | Axis | Reader | Body must contain |
|---|---|---|---|
| **Audit issue** (one, cross-cutting) | capability × delivery path | developer | requirement + an audit table whose last column is **"test loop closed?"** |
| **Module test issue** (N, functional) | functional module × data correctness | tester | version block + flow + cases + green table + evidence rule |

#### 3.8.1 The audit table's last column is a closed-loop status, not "done"

Every row is a development item; the final column answers **"is this item verified end-to-end, or merely implemented?"** — never "开发完成".

| Development item | Path A | Path B | Path C | Test loop closed? |
|---|---|---|---|---|
| <capability> | ✅ registered | ✅ paged read | 待验 → see #N | 待验 / 已闭环 |

- Status vocabulary: `✅ 已闭环` (evidence exists) · `待验` (implemented, unproven) · `未接` (absent) · `不涉及` (path does not apply to this item).
- `不涉及` is mandatory where a path genuinely does not apply — a blank cell reads as "forgotten".
- Each `待验` row must point at the module test issue that will close it.
- The audit issue stays **open** and owned by the developer; test issues do not close it — only evidence does.

#### 3.8.2 Test issue skeleton (one per functional module)

```markdown
## 本包                      # version, pipeline id, package name/bytes, repo coordinates
## 这个模块是什么             # what a user does with it, in one paragraph
## 测试前准备                # minimum sample to create, with counts
## 测试流程                  # numbered steps a tester can follow verbatim
## 用例                      # see 3.8.3
## 如何才算 green             # grid: | 格 | PASS 判据 | + explicit FAIL examples
## 开发侧已验 / 未验         # what was already proven (do not re-do) vs untouched
## 回报方式                  # what to post back; what must never be posted
## 关联                      # slice records, spec, sibling module issues
```

Rules that make the difference between a usable issue and a wish:

- **Green criteria are decidable**: a number, a boolean, or a named column — never "looks normal / works fine".
- **Always pair the green grid with FAIL examples.** A tester who only knows the happy path reports "passed" for a missing table.
- **Say what development already verified** and with what evidence; otherwise the tester re-runs it and both sides burn a cycle.
- **Mark environment-dependent criteria** ("needs a logged-in desktop session", "needs the vendor browser installed") with `INVALID`/`NOT RUN` as acceptable outcomes — never let a missing environment be reported as a defect.
- **Confidentiality**: state explicitly that credentials, plaintext cookie values, card numbers and full personal data are never pasted into the issue; ask for counts and booleans.

#### 3.8.3 Case format (one block per verifiable behaviour)

```
### 用例 N · <short name>
- 前置：<environment / sample state>
- 操作：1) … 2) … 3) …
- 观察点：<which table / column / screen>
- PASS：<number or boolean>
- FAIL：<the inverse, concretely>
```

This is the smallest unit a tester can report on. A module issue with a case block per behaviour beats one long prose flow: each block yields a verdict, and the verdicts compose into the green table.

#### 3.8.4 Evidence: a verdict needs a number and a screenshot

- Every PASS/FAIL carries **a measured number and one screenshot**; a bare "通过" is not evidence.
- **AI-run verification attaches its own screenshots** the same way (out of the tool that drove the run), labelled with the case number — an automated run's output is evidence only if it is reproducible and attached, not asserted in prose.
- Screenshots are scrubbed before attaching: no credentials, no plaintext secrets, no real personal data (see §3.6).
- When the same screenshot would serve two issues, attach it to the module issue and link, do not duplicate.

#### 3.8.5 Anti-patterns (each one observed)

| Anti-pattern | Why it fails |
|---|---|
| One test issue per development slice | Reader sees implementation units, not capabilities; two slices touching one module split its verdict |
| Audit issue whose table says "✅ 开发完成" | Implementation is not verification; the column must be "test loop closed?" |
| Green criteria written as prose | Untestable; the tester guesses and reports a false pass |
| Test issue that never says what dev already proved | Duplicate work, and known gaps stay hidden |
| Both archetypes without cross-links | Developer looks at the audit, tester at the module issues; neither notices the missing path |
| Closing module issues on the author's authority | Only evidence closes the loop; the reporter confirms (see §5) |

---
