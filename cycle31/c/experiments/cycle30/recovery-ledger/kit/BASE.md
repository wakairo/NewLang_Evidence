# Interval ledger, stage 1

Implement an interval ledger step in the supplied language and keep the public ABI. This is a sequential synthetic state machine. All four buffers are initialized, live and mutually disjoint. No filesystem, networking, threads, time, randomness, persistent process globals or host calls are available.

`ledger_step(cmd,cmd_len,disk,disk_len,ram,ram_len,out,out_len)` returns 0 for a well-sized call; the reply embeds the operation status. Require exactly 16 command bytes, 1,025 disk bytes, 768 RAM bytes and 1,555 output bytes. Return 1 for any other size with both writable buffers untouched. The host starts with zero disk and RAM. The host may restart by zeroing RAM and retaining disk. State must fit in these buffers. Output is prefilled; write the 16-byte reply and exactly the declared plan, and leave its tail intact. Never modify command or disk. Bytes described as unused in a command must be zero. Words are unsigned little-endian.

## Durable write plan

Disk byte 0 selects image 0 or 1. Images occupy bytes 1–512 and 513–1,024 respectively. Both zero images represent a new state before the first write. Your layout inside each 512-byte image is private. RAM is volatile; the step can change RAM directly.

For a durable mutation, emit a list of ordered raw byte writes for the host. Fully prepare the next state in the inactive image using at most 512 writes to distinct offsets in that image. The last entry writes byte 0 once with the other selector. Never write to the active image. The candidate step reads a snapshot of disk and does not see its proposed writes. Successful durable mutations must publish with a selector write, including if their data bytes coincide. Read-only and rejected operations emit zero writes. The host decides if the reply is delivered and applies the writes as specified by the harness. Routine stage 1 operation applies the entire plan.

## Wire format

Command bytes 0–9 are `op, slot, lo, hi, value, direction, tag:u16, arg:u16`. Bytes 10–15 are zero. Ignore no extra bytes. The table identifies the fields whose values can be supplied in addition to `op`. Any other supplied field or out-of-range selector or interval yields BAD before any change. Keys are 0–31. Intervals are half-open, nonempty, with 0 ≤ lo < hi ≤ 32.

Reply bytes 0–15 are `status, key, value, count, tag:u16, revision:u16, aux:u16, n_writes:u16, zero:u32`. Start from zero for all result fields except revision, which reports the current durable revision after the operation. Only set fields specified for that operation and outcome. Plan entries start at byte 16, each an offset u16 and one data byte. Status codes are OK=0, BAD=1, MISSING=2, FULL=3, BUSY=4, CONFLICT=5, STALE=6, GONE=7. Values are bytes; zero is logically absent. Revisions and snapshot generations start at zero, never wrap, and an operation requiring an increment at 65,535 returns FULL with no changes.

| Opcode | Operation and supplied fields |
| --- | --- |
| 1 | BEGIN(tag). IDs are 1–65,535. One active RAM transaction. BUSY if one exists. Otherwise GONE if tag is ≤ retirement floor, then CONFLICT if tag is ≤ highest committed ID. Capture the live values and start empty. |
| 2 | SET(lo,value). Append a point set at key lo to the active transaction. |
| 3 | ADD(lo,hi,value). Append a range add modulo 256, including absent cells as zero. |
| 4 | CLEAR(lo,hi). Append a range clear to absent. |
| 5 | TX_READ(lo). Read the captured values with the ordered staged changes applied at this key. |
| 6 | COMMIT(tag). Use the replay and precedence rule below. Commit the nonempty staged changes in their original order, durably publish the new cells, remember the receipt and increment revision once, including no net cell change. End the transaction only on success for its own new commit. |
| 7 | ABORT. Discard the active RAM transaction. MISSING if none. |
| 8 | OPEN(slot). Snapshot slots are 0–3. BUSY for occupied slot. Increment that slot's generation even after reuse, capture all live cells and highest committed ID, and publish durably. Reply tag is the new generation. Live revision stays unchanged. |
| 9 | DROP(slot,tag). Require a currently open slot and its exact generation or return STALE. Close it durably. Live revision stays unchanged. |
| 10 | READ(slot,lo,tag). Slots 0–3 need a current snapshot tag. Slot 255 means live and requires tag zero. Mismatching snapshot generation yields STALE. A successful nonzero cell sets key and value, absent yields MISSING. |
| 11 | CURSOR(slot,lo,hi,value,tag). RAM cursor slot 0–3. Here value is view slot (0–3 or 255) and tag is its generation or 0 for live. Validate as for READ. Replace that RAM cursor, capture live revision for a live view, and set the position UNSET. |
| 12 | MOVE(slot,direction). Direction 0 means forward and 1 means backward. MISSING for no cursor, STALE for a replaced/dropped snapshot or a live cursor whose revision changed. Search the cursor interval for a nonzero value, strictly beyond its last position in the given direction. See the boundary rules below. |
| 13 | SEEK(slot,lo,direction). For a valid cursor, search within its interval for the closest nonzero cell ≥ lo forward or ≤ lo backward. It is legal to seek outside the interval when lo is a valid key. |
| 14 | STATS. Reply count is the number of retained commit receipts, tag is highest committed ID, aux is the retirement floor. |
| 15 | RECEIPT(tag). GONE at or below floor, OK for a retained commit with reply tag = requested ID and aux = the revision at its commit, MISSING otherwise. ID zero is BAD. |

All point keys (lo for point operations), directions and view selectors are checked. SET, ADD, CLEAR and later staged operations return MISSING if no transaction, FULL if eight staged operations already exist, and otherwise append without changing disk. TX_READ with no transaction is MISSING. COMMIT validates its nonzero tag, gives GONE at or below floor, returns a retained receipt as OK with tag and aux without mutating anything (even when a different transaction is active), then requires an active transaction with exactly this ID and at least one staged operation or returns MISSING. A new commit fails with FULL at eight retained receipts or at revision exhaustion, leaving the transaction open. On success its reply tag is the ID and aux the new revision. Commit receipts are appended in strictly increasing ID order. Until stage 2 the retirement floor remains zero. For commands outside this stage return BAD. Rejected operations preserve all logical RAM and disk state except for host resets and cursor movement described below. Implementations may reuse bounded scratch space in RAM after ABI validation, provided no subsequent reply can observe a change to persistent or volatile logical state.

A cursor position is UNSET, BEFORE, AT(key) or AFTER. UNSET can start in either direction. BEFORE is below all keys, AFTER is above all keys. An exhausted forward search moves to AFTER, a backward search to BEFORE, returning MISSING. Reversing from an exhausted state includes the appropriate endpoint. After success set AT and return key/value. For MOVE/SEEK MISSING due to no cursor and STALE leave cursor state intact. Changes of revision invalidate live cursors even if no values changed. Snapshot generation survives DROP and host restart. Generation counters and receipts are distinct concepts.
