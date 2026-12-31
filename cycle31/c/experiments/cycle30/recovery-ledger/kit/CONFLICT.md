# Stage 3, maintenance writes and optimistic conflicts

All earlier operations remain. Each key has a durable last-write revision (initially zero). A transaction remembers the live revision at BEGIN. Keep TX_READ on its captured cells regardless of intervening writes.

| Opcode | Operation and supplied fields |
| --- | --- |
| 21 | EXPECT(lo,hi,value). Stage a predicate that all cells in the interval equal this byte, including absence as zero. Count toward the eight-operation capacity. TX_READ skips EXPECT. |
| 22 | PATCH(lo,value). Durably write one cell outside the transaction, even while it is active. Increment revision and mark that key with the new revision even on a no-op value. Keep the active transaction and its captured view. Does not create a commit receipt. |
| 23 | RESTORE(slot,tag). Durably restore live cells from a valid snapshot (STALE if invalid). Increment revision and mark every key with the new revision, even where cells have not changed. Keep the open snapshot, retirement job, active transaction and all receipts. |

For a new COMMIT only, first apply the existing validation, replay, missing and capacity rules. Then reject with CONFLICT if any key touched by an operation or EXPECT has a last-write revision greater than the captured revision. Check versions even if the bytes have changed back to their original values. For disjoint intervening activity, construct the candidate live cells from the *current* durable values and apply operations in order. Evaluate each EXPECT at its exact position in that ordered overlay. A failed EXPECT returns CONFLICT with no change to live cells, versions, receipts, revision or open transaction. On success stamp keys touched by SET/ADD/CLEAR with the new revision. EXPECT covers keys for conflict detection but does not write them. A successful EXPECT-only transaction still commits a receipt and advances live revision.

Keep these semantics across any physical cut, reopening, retirement, cursor direction change and snapshot slot reuse. A stale generation, no-op PATCH, or exhausted cursor is observable even when the bytes of the live values are unchanged.
