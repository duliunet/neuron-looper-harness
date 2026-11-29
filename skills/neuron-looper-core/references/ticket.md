# Ticket close-out (Stage 8b)

> Core reference (`neuron-looper-core/references/ticket.md`), shared by every `<prefix>-looper-milestone` instance; project parameters live in the instance's `references/project.md` and siblings.  **Read when**: the round came from a tracked ticket (issue), at Stage 8b — and before claiming any part of a ticket is unreadable. Untracked rounds never read it.

### Ticket close-out (Stage 8b) — resolution comment + "awaiting verification"

When the round originated from a tracked ticket (a GitLab issue and the like), SHIP
is not the end: the person who filed it still has to learn what happened and be able
to check it. Two actions, both **after** the gates are green and the push landed,
both through the tracker skill (★EXPLICIT INVOKE★ — never hand-rolled API calls):

1. **Post a resolution comment** on the ticket.
2. **Add the "awaiting verification" label** (this project's exact string — see below),
   handing the ticket back to the reporter for acceptance.

**Do not close the ticket.** The loop's gates prove *the change works*; only the
reporter can confirm *their problem is gone*. Closing on our own authority takes that
call away from them — the label says "ready for your check", which is the honest state.

**Open the comment by @-mentioning the ticket's AUTHOR** (the reporter) — read it from
the ticket's `author` field, never from the assignee. The assignee is usually whoever
did the work (i.e. us); mentioning them notifies nobody who is waiting. This is a
per-ticket lookup, never a name written into the skill.

**Comment skeleton** — every section earns its place, and the last one is not optional:

| Section | Content | Why it is there |
|---|---|---|
| Opening | `@<author>` + one line: confirmed / not reproducible / works as designed | The reporter learns the verdict in the first line |
| Root cause | The actual mechanism, with the smallest diagram or code path that shows it | Distinguishes a fix from a symptom patch |
| The fix | Before/after table of the affected cases — including the cases that **did not** change | Shows blast radius; unchanged rows are evidence of restraint |
| Commits | Table of repo / branch / commit — one row per repo touched, with any repo **not** merged to the mainline flagged as such | Ties the claim to reviewable artifacts; matches the full-push rule |
| Verification | Which gates ran and what they proved (unit / compile / smoke / domain verdict) | Distinguishes "compiles" from "verified" |
| **What was NOT verified** | Every gap, each with the reason it could not be closed here and who must close it | **The most important section — see below** |

**The "not verified" section is mandatory and must never be empty of honest content.**
If everything really was verified, say so explicitly in one line. A close-out comment
that lists only successes reads as a stronger guarantee than the work supports, and the
reporter accepts it on that basis. State environment gaps (no hardware here, no build
toolchain installed, platform not available), anything covered only by unit tests rather
than a real run, and any branch left unmerged — each with what would close it.
This mirrors the loop's own rule that green gates are a claim about what was measured,
never about what was not.

**Read the whole ticket before claiming a gap — body, comments, AND attachments.**
Requirement tickets in particular carry their real constraints in screenshots (what the
screen looks like, which field, what wording), with the prose reduced to one line. A
screenshot the reporter annotated is usually the single most informative artifact on
the ticket.

**"I can't read it" is a claim to verify, not an excuse to reach for.**
A forge's *web* path for uploads typically demands a browser session and will redirect
an API call to a login page — but that says only that *that route* needs a session,
never that the file is unreachable. Forges normally expose token-authenticated endpoints
for the same file (often more than one: by opaque secret, and by numeric id from a
listing endpoint). Try them before concluding anything.

**The general rule: between "one route failed" and "this is unobtainable" lie all the
routes not yet tried.** A single failure is evidence about that route, never about the
resource. Raise the bar further when the conclusion would **create work for someone
else** — "I couldn't read it, please retype it" spends their time to save ours, so it
needs more evidence than a normal finding, not less. Field record: two separate sessions
each stopped at the first redirect, declared the screenshots unreadable, and asked the
reporter to retype what the images already showed; both were wrong, and the working
endpoint succeeded on the first attempt once actually tried.

Only after genuinely failing should the comment say so. Asking the reporter to retype
what a picture already shows — when the loop could have fetched it — pushes our work
onto them and reads as diligence while being the opposite. If something truly was
unreadable, name it: the reporter may otherwise assume a detail was accounted for when
it never was.

**The "awaiting verification" label is a per-project slot, not a fixed string.** Fill it
at generation time with the tracker's real label. Trackers commonly carry several
near-identical labels ("awaiting verification" / "awaiting self-test" / "to be
determined"); a blind write creates a lookalike duplicate instead of failing loudly,
because most trackers silently create unknown labels on write. Resolve the exact string
against the project's label list before writing, and stop and ask when the intended one
is absent rather than inventing it.

