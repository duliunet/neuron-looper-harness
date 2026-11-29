# Anchor contract

> **Read when**: defining or changing a case's anchors.


## Why a contract

A case lives as long as its anchors do. Once an anchor is treated as "just another attribute",
three months later the code holds a pile of near-synonyms (`record.item` / `records.item` /
`recordItem`) and the cases rot with them. So anchors are governed like an interface.

## Naming

- Shape: `<page-or-component>.<meaning>`, lowercase, dot-separated — `connect.ip`, `task.host`,
  `launch.license`.
- Meaning over position: name **what the element is**, never where it sits.
- Collections are plural: `records.item` (list row), `task.row` (table row); single elements are
  singular.
- **Forbidden**: values that change per run (ids, timestamps, record numbers); layout information
  (left / top / col2).

## Append-only

- Add: any time, existing cases unaffected.
- Rename: every case referencing it must change in the **same commit**, and the commit message
  says so.
- Remove: mark `@deprecated` for one round, confirm no case references it, then delete.

## Stability tiers

| Tier | Meaning | May a case depend on it? |
|---|---|---|
| `stable` | A semantic element that will exist for a long time | ✅ |
| `volatile` | Temporary debugging aid; may disappear with a UI change | ⚠️ `draft` cases only |
| `deprecated` | Scheduled for removal | ❌ |

## Verification

- The anchor list is mechanically extractable: `grep -rn "data-smoke=" <src>`, compared against
  the set referenced by cases. The difference "referenced by a case but absent from source" is the
  first signal of rot.
- Run that comparison on every release; a non-empty difference blocks the `trusted` set.
