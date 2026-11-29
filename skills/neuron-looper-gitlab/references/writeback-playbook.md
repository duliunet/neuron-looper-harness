# neuron-looper-gitlab — moved from SKILL.md (§6, §7, §8, §9)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 6. Corpus write-back (every round's coda)

| What was learned | Where it goes |
|---|---|
| Repo ↔ milestone mapping; the GitLab host and ports | **The owning project's `<prefix>-looper-milestone/references/gitlab.md`** — **not this skill** |
| **Which repos are out-of-domain, and each owner's GitLab username** | Same — that project's `<prefix>-looper-milestone/references/gitlab.md`. Record it once the question panel settles it, so later rounds stop re-asking |
| Generic GitLab API traps (encoding, permission-404, timeouts, proxies, uploads) | This skill, §1–§3 |
| Deployment / backup / container issues | That workspace's GitLab operations skill |
| CI concerns | That workspace's CI skill |
| Domain technical verdicts | The target milestone's own case-law section |

**The dividing test**: still true at a different company on a different GitLab →
this skill. True only for one project in this workspace → that project's milestone.

---

## 7. Default playbook (a bare invocation follows this; do not ask "what should I do")

```
① §1.6 connectivity self-check ─── 401/000 → guide per §1.5/§1.6, stop
        ▼ 200
② §2.1 scan the project directory for GitLab sub-repos ── none → ask where the project is
        ▼
③ §3.2 aggregate open issues across repos, report as a table
        ▼
④ Question panel: which issue this round (with only one, still recommend and confirm)
        ▼
⑤ §3.3 fetch its full body + comments → §3.4 fetch and READ any attachments
        │   (writing issues rather than consuming them? → §3.5 resolve templates,
        │    labels and the title convention from the project BEFORE composing;
        │    → §3.6 scrub real identifiers out of every body BEFORE posting;
        │    → §3.7 full URL for every cross-project issue reference)
        │   → §4 route → ★EXPLICIT INVOKE★ neuron-looper-harness (default) → milestone
        │   handing over the §4.5 git contract: pull each repo first, full push when green
        ▼
⑥ Done (and pushed) → open the MR automatically when the forge is bound (§5.3c)
        │    only with an issue reference (none → stop and ask); after creating it (forge
        │    CLI or API) re-read the issue's related MRs; not linked → report "link unverified"
        │    → §5 ask before writing back → resolution comment
        │   + awaiting-verification label → §6 corpus write-back
```

---

## 8. When to stop and ask the user

- The user's role (frontend / backend / product / test) is not stated and cannot be
  read from the workspace corpus (§4.6) — ask before touching any repo
- Token missing / 401 (§1.5)
- The GitLab HTTPS port cannot be derived from repo information (§1.3)
- No GitLab sub-repo found under the project directory
- Routing miss or ambiguity (§4.3)
- The issue's terms conflict with the target repo's in-flight spec (§4.4)
- The issue describes code behavior that measurement contradicts (discipline 2)
- The out-of-domain owner cannot be resolved (§5.3b)
- The intended label does not exist in the project (§5.5)
- Before commenting on / labeling / closing any issue (§5)
- A fact seems necessary to an issue but exists only outside the committed code —
  scrub it per §3.6; if it truly cannot be scrubbed without gutting the point, ask
  the user before posting rather than deciding disclosure alone

---

## 9. Case law

This skill keeps no case law. Concrete rounds — what went wrong on which issue and how it was
measured — are written to the **target project's milestone**: `<prefix>-looper-milestone/references/case-law.md`.
Distil only the generic trap back into §1–§3, with no dates, project names or identifiers.

## Appendix W — Per-project GitLab conventions live in each project's milestone

This skill holds no deployment facts. Everything specific to one project — its tracker
project, title shape, label vocabulary and colours, who owns which repo, who runs real-machine
smoke, handoff deliverables already shipped — lives in
`<prefix>-looper-milestone/references/gitlab.md`, next to that project's specs and case law.

**Lookup** (after §1.3 resolves the host and §2 the group):
1. Glob `*-looper-milestone/references/gitlab.md` under the skills directory.
2. Pick the file whose project table (` the issue's tracker project **or** the code repo
   the issue targets. The tracker is chosen by product line, not by the directory the code
   sits in — so match on the table, never on the path.
3. No match → discover the conventions per §3.5, confirm with the user, and write a new
   `<prefix>-looper-milestone/references/gitlab.md` into the owning project's milestone. Conventions shared by several
   projects are copied into each project's file; when one changes, update the others.
