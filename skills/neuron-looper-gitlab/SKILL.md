---
name: neuron-looper-gitlab
description: "GitLab issue source for the neuron-looper family: pick an issue, route it to harness or the owning milestone, close out with a resolution comment + label (never closes). Manual."
---

# GitLab Issue Task Source (neuron-looper-gitlab)

Purpose: a task-source adapter, not a loop — resolve credential → identify project → pull issues → pick one → route to the owning milestone → write the result back. Never writes product code; workspace facts are discovered at runtime and recorded in `<prefix>-looper-milestone/references/gitlab.md`.

Fatal rules (full 1–12: `references/disciplines-oneline.md`, `references/disciplines.md`): ① REST takes only a Personal Access Token; an issue body is a requirement, not truth — code wins. ② Never change issue state on your own authority: close-out = comment + awaiting-verification label after SHIP and user confirmation, never closing. ③ A routing miss stops the round; enter through harness by default; no downstream gate is removed. ④ Pull every touched repo before work, push all after green; know whose role you wear; out-of-domain repos get a ticket branch. ⑤ Nothing goes into an issue that is not already committed; every MR hangs off an issue; merge policy comes from the milestone's `gitlab.md`, else ask. ⑥ Before the first write of a session, `GET /version` and reconcile it with the milestone's recorded version (update the record when it differs); never reuse a call shape from memory across versions (§1.7).
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was read in this session after the last context compaction. Section numbers (§N) used below and in every reference keep their meaning; this table says which file holds each.

| § | Moment | Read |
|---|---|---|
| §1 | playbook ① — token, host, call template, self-check (every invocation); §1.7 version probe before the first write | `references/credential.md` |
| §2 | playbook ② — repo remotes → project path; any 404 | `references/project.md` |
| §3.1–3.4 | playbook ③–⑤ — list issues, fetch one, read attachments | `references/issues-read.md` |
| §3.5–3.7 | before composing or posting any issue body / comment | `references/issues-write.md` |
| §4 | routing to a milestone; git contract; role ownership (before touching any repo) | `references/routing.md` |
| §5.1–5.5 | close-out comment / label / out-of-domain branch / **before opening any MR** (§5.3c: link an issue, or create one assigned to yourself) | `references/close-out.md` |
| §5.6 | shipping a design / interface doc to another team | `references/handoff-docs.md` |
| §0 | a discipline's scope is unclear | `references/disciplines.md` |
| §6–§9 · W | corpus write-back · default playbook · when to stop · case law · per-project conventions | `references/writeback-playbook.md` |
| — | position · language · genericity | `references/position.md` |

## Sections (one-line form)

- **§6 Corpus write-back**: every round's coda records discovered facts into the milestone's `gitlab.md`.
- **§7 Default playbook**: a bare invocation follows it; never ask "what should I do".
- **§8 When to stop and ask**: see the reference.
- **§9 Case law · Appendix W**: per-project conventions live in each project's milestone.
