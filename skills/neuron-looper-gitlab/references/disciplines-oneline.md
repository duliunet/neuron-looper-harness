# neuron-looper-gitlab — moved from SKILL.md (§0)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 0. Supreme disciplines (one-line form; full text in `references/disciplines.md`)

1. **Credentials are not interchangeable** — the REST API takes only a Personal Access Token; an SSH key cannot drive it. Help the user configure a token.
2. **An issue body is a requirement statement, not truth** — re-verify every claim about current code; code wins, report the divergence. Read body, comments AND attachments (they are retrievable).
3. **Never change issue state on your own authority** — comment / label / close only after the milestone's SHIP and with the user's confirmation; standard close-out = comment + awaiting-verification label, never closing.
4. **A routing miss stops the round** — no milestone for the repo → question panel; never grab one and run.
5. **This skill removes no downstream gate.**
6. **Enter through `neuron-looper-harness` by default**; harness unavailable → straight to the milestone, no gate removed.
7. **Pull every touched repo before work, push them all after green** — hand that contract downstream.
8. **Nothing goes into an issue that is not already in committed code** — keep measurements, drop identities; internal instances are not exempt.
9. **Out-of-domain repos get a dedicated ticket branch**, never someone's mainline; resolve the owner, never guess the @. **Every MR hangs off an issue** — find one to link first, otherwise create one assigned to yourself (§5.3c).
10. **A SHIP round opens its own MR once the forge is bound** — remote host plus a reachable token, both read from configuration. Opening is automation; **merge policy and owner-assignment come from the owning milestone's `<prefix>-looper-milestone/references/gitlab.md`** — if that reference is absent, ask rather than assuming a policy. The MR URL goes back to the issue or spec. A failed creation is reported with the branch name, not retried blindly.
11. **Know whose hat you wear before pushing** — role unclear → ask before touching any repo; another role's repo is out-of-domain.
12. **Probe the GitLab version before the first write** — `GET /version`, reconcile with the milestone's recorded version and update it when it differs; API call shapes and link formats come from that version's docs, not memory (§1.7).

---
