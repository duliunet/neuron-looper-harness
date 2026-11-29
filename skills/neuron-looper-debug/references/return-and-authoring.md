# neuron-looper-debug — moved from SKILL.md (§4, §5)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 4. Return contract

Open with the caller's status flow and testify tally. Add one row per independently
verified boundary; do not promote a lower boundary's PASS to the next one.

| Boundary | Target/version/session | Expected vs actual | Verdict | Evidence |
|---|---|---|---|---|
| Command / terminal / desktop / product effect / cleanup | <identity> | <comparison> | <testify verdict> | <path; screenshot when visible> |

Report cleanup and restoration explicitly, including leftovers. End with testify's
findings table and its derived receipt when a smoke gate is in scope. Diagnosis-only
work returns a supported conclusion or the precise unresolved fork, not `smoke✓`.
Archive only necessary sanitized evidence under the caller's evidence policy;
credentials, personal messages, raw databases and unrelated desktop contents stay out
of the skill and repository.

## 5. Authoring and maintenance

Keep this router generic: no deployed endpoints, machine inventory, project commands,
dated incidents or measured results. Put those in the selected project reference;
link to existing specialist recipes instead of copying their implementation details.
New projects add one reference and one routing-table row. This skill grants no
extra restriction on subagents either; use them freely and keep the calling
workflow's gates.
