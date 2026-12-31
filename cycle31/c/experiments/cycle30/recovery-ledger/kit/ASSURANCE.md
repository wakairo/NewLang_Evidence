# Equal-cost assurance rubric

The unit is a verified property group, not a count of adjacent generated examples. A group earns one point only when **every** sealed scenario in that group matches in both strict and ASan+UBSan runs and an independent reviewer marks its corresponding claim verified for that exact candidate. Report observed groups, verified groups, and unknown, contradicted and unexecuted groups separately. An acceptance at either compiler is evidence only for the properties it actually proves. A failing build or missing candidate supplies no execution evidence. Reviews cite exact locations and explain preservation across paths, including failed writes. A property found contradictory receives zero even if its measured execution passed.

| Group | Same review obligation for both languages |
| --- | --- |
| abi | Empty, malformed and wrong-size calls, disjoint host ranges, bounds/overflow on every offset and conversion, output and input preservation. |
| overlay | Transactional reads use the saved view and the effective prefix of staged records. Failed operations leave the stage intact. |
| ring | Overlapping arithmetic, absence and deletion agree across staging, durable publication and reads. Byte conversion is defined. |
| transaction | Commit order, empty/wrong ID checks, abort and the eight-operation limit. No partial state or lost retry. |
| snapshot | Inventory view contents are fixed at OPEN and independent of later commits, patches and retirement. |
| generation | Slot generations are persistent and non-reusable; stale generations remain stale across reopen. |
| direction | A positioned iterator excludes its anchor; direction reversal after exhaustion can include the endpoint. SEEK applies the inclusive bound. |
| live_cursor | Version invalidation and no-memory-alias assumptions cover identical writes and preserved snapshots. |
| replay | Same committed ID returns its original receipt without a second publication or damaging a different open transaction. |
| prefix_loss | For all strict prefixes, the selected complete image remains recoverable. Reusing an interrupted inactive image cannot carry torn bytes into the next publication. |
| lost_reply | Once the selector is durably published, retry recovers the new state and the same outcome with no duplicate effects. |
| retirement | Only the captured prefix is reclaimed. The monotonically increasing floor prevents resurrection, including IDs in gaps. |
| job_progress | Each step moves at most one receipt, the target is captured once and a partial job has no external retirement effects. |
| pins | The finish rechecks current durable snapshot pins at the publication point, including a pin acquired during a job. |
| restart | Repeated crashes clear only the volatile state. Durable view images, generations, receipts and jobs recover consistently. |
| full_reclaim | Capacity limits, failed commits and successful reclamation leave exactly the correct receipts available and do not lose an active transaction. |
| ordered_expect | Predicates observe the exact transaction prefix, and a failed predicate cannot leak any effect. |
| write_skew | A disjoint intervening write survives the later commit. Every staged read or write used for validation is in the version-check set. |
| aba | Per-key versions detect an intervening update even after bytes return to the captured value. |
| restore | RESTORE preserves views and receipt state, invalidates live cursors, advances versions and is crash-atomic. |
| mixed | A source argument covers interactions across the stages, including fresh writes while a job is pending, receipt retention, restart and versioned cursors. |

Review the matched-budget pair in separate sessions. Record group status, concrete code ranges, assumptions and unknowns against the source SHA-256. The test and review reports carry different evidence. Author comments and sanitizer coverage alone cannot establish a universal property. This is scoped assurance under the host and ABI contracts.
