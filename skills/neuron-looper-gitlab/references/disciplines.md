# Supreme disciplines — full text

> neuron-looper-gitlab reference. **Read when**: a discipline's scope is unclear
> `SKILL.md` keeps the one-line form of every rule and the default playbook; this file holds the procedure, commands and reasons.

## 0. Supreme disciplines (violating one voids the round)

1. **Credentials are not interchangeable.** An SSH key does `git clone/pull/push`;
   the GitLab REST API accepts **only a Personal Access Token**. When the user says
   "use my GitLab key" they mean "use the GitLab access I set up" — **an SSH key
   cannot drive the API at the protocol level**, so the only move is to help them
   configure a token.
2. **An issue body is a requirement statement, not a source of truth.** Every claim
   it makes about current code is a **stale lead**, to be re-verified against the
   code before work starts (same discipline as each milestone's "code is the only
   source of truth"). The issue was written in the past; the code lives now. When
   they disagree, **the code wins and the divergence is reported to the user.**
   **Read the body, the comments, AND the attachments** (§3.4 — attachments really
   are retrievable). Making the reporter retype what a screenshot already shows
   hands them work this skill can do itself.
3. **Never change issue state on your own authority.** Commenting, labeling, and
   closing are **outward-facing actions**: only after the milestone's SHIP verdict
   and only with the user's confirmation (§5). **The standard close-out is "comment
   + apply the awaiting-verification label", not closing** — the gates prove the
   change works, but only the reporter can confirm their problem is gone.
4. **A routing miss stops the round.** When a repo maps to no milestone skill, put
   the choice to the user through the question panel. **Never grab a milestone and
   run it anyway** — entering the wrong domain voids the round.
5. **This skill removes none of the downstream gates.** Once routed, the milestone's
   full chain runs — nothing is waived because the work arrived from an issue.
6. **Enter through `neuron-looper-harness` by default** (§4.4). Harness handles the
   grounding and the closing summary; the milestone owns the gate chain. If harness
   is unavailable, go straight to the milestone — **with no gate removed**.
7. **Pull every touched repo before work, push them all after green** (§4.5). This
   skill runs no git itself, but must hand the contract to the downstream loop —
   issue-driven rounds are inherently cross-repo and are where a repo most easily
   goes unpushed.
8. **Nothing goes into an issue that is not already in the committed code** (§3.6).
   A tracker is read far beyond the engineering team, so real identifiers, real
   names, real accounts, and verbatim customer data must never be written there —
   **keep the measurements, drop the identities**. This applies to issue bodies and
   close-out comments alike, and it is not waived by "it's an internal instance".
9. **Out-of-domain repos get a dedicated ticket branch, never someone else's
   mainline** (§5.3b). Cross-team edits land on `fix/<slug>-<issue>`, and the
   close-out comment `@`-mentions the owner with what they still need to do.
   **Resolve the owner, never guess** — a repo's git identity often has no GitLab
   account, and a guessed mention fails silently.
10. **Know whose hat you are wearing before you push anywhere** (§4.6). The user
    acts in one role — frontend / backend / product / test — and repos are divided
    along those roles. **Role unclear → ask the user before touching any repo; do
    not infer it from the request.** Role clear → a repo that belongs to another
    role is out-of-domain: **never save to its mainline (`main` / `dev` /
    `master` or whatever it calls its trunk)** — branch off it, and in the issue
    `@` the developer who owns that repo **only when they can be determined**;
    when they cannot, ask the user or leave the mention out. A wrong `@` is a
    silent no-op; a push to someone else's trunk is a change they never reviewed.

---
