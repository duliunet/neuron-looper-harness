# Workspace entry and recovery

Read on session entry, after compaction and before a new slice. Resolve the project from the user's explicit milestone or the active project pointer. If ambiguous, stop and ask. Use the configured skills root.

1. Read the required instance genome before the spec. Stop and flag a missing genome. Run the alignment preflight in `neuron-looper-core/references/spec-control.md` § ALIGN.
2. Resolve the working spec through the project's `.active-spec` pointer. Read its state head, current slice and pending decisions directly. Recover the current phase and apply its stage read table. Never infer approval from a pointer.
3. In shared workspaces, optionally use `neuron-looper-harness/scripts/spec-lock.py` per core `spec-control-detail.md`. Check status, acquire with a stable session owner, renew with heartbeat and release at close or handoff. Never take over a live claim without explicit permission.
4. Record the anchor check and any missing inputs in the instance's repo map during setup. Keep project facts in the instance. Run required Skill calls and record actual coordinates for each slice.
