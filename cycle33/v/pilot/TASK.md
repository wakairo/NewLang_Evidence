# The task: a generation-indexed recovery ledger

Implement the generation-indexed recovery ledger in the assigned language as one
self-contained source file. All initial requirements are present from the start.
Use the assigned language and the fixed host ABI below. The candidate owns
all application state. Do not delegate state transitions, allocation policy,
conflict checking or record interpretation to other languages or the harness.
The workload is sequential, with no re-entry. The host supplies valid ABI values
and only the faults defined here. Legal application input can still return errors.

## ABI and representation

Export `void pilot_main(void)`. The host starts with empty durable storage, no
published generation, no receipts and serial zero. Read the operation count at
`uint64_t pilot_get(uint64_t index)` index zero. Each operation is six u64 words
`opcode,a,b,c,d,e`. Operation indexes start at zero. Call
`void pilot_control(uint64_t operation_index)` exactly once at the start of
each operation, then `void pilot_out(uint64_t kind,uint64_t a,uint64_t b,uint64_t c)`
exactly once for its result. Do not use standard streams or private OS facilities.
Unused input and output words are zero. Release remaining owned resources before
returning from the entry point.

The key universe is u32, and interval endpoints are u64 in `0..2^32`. An interval
is [lo,hi). Equality is an empty interval, inversion is invalid, and out-of-range
endpoints are a range error. Values are u32 including zero. A generation has sorted,
disjoint intervals with equal adjacent values coalesced. Public generation serials
are u64, start at 1, increase exactly once per successful publication, and are never
reissued in the same ledger. A discard does not reset the serial. The two tables
representing published bounds and values must be independently acquired logical
resources, acquired in either order. Empty snapshots require no table storage.
Holding the current content while preparing a replacement is required.

Immediately before the corresponding alloc or realloc call, tag its role with
`void pilot_alloc_role(uint64_t role)`. Role 1 is the bounds table, 2 the values table,
and 3 committed receipt history. Role 0 or no tag is auxiliary allocation. A tag
describes the next call only. A round with two independent resource acquisitions
cannot be implemented by labeling one allocation twice. A nonzero-size failed
allocation returns failure. The harness observes allocation identities, frees and
total live state independently. Test fixture operation counts, storage capacity
and boundary seeds are not software bounds or admissible proof assumptions.

## Operations

| Opcode | Operation and arguments | Result |
| ---: | --- | --- |
| 1 | SNAPSHOT(lo,hi,value). Direct independent creation of a replacement containing this interval. | OK, serial, normalized interval count, 0 |
| 2 | QUERY(generation,key). Generation 0 selects current. | FOUND,actual serial,value,0 or ABSENT,actual serial,0,0 or NO_GENERATION,0,0,0 |
| 3 | STATE(generation). Generation 0 selects current. | OK,actual serial,interval count,0 or NO_GENERATION,0,0,0 |
| 4 | INTERVAL(generation,index), zero-based normalized rows. | OK,lo,hi,value or ABSENT,serial,0,0 or NO_GENERATION,0,0,0 |
| 5 | DISPOSE. Close visible state, preserve serial and receipts. Repeating on empty succeeds. | OK,0,0,0 |
| 6 | BEGIN. Start an empty batch and discard any pending proposal. | OK,0,0,0 |
| 7 | ADD(id,lo,hi,value). Record a proposed operation. Content is validated when publishing. | OK,0,0,0 for accepted staging, or OOM,0,0,0 if unavailable |
| 8 | COMMIT. Apply the batch in offered order. The last writer on an overlap wins. Zero new operations never advance the serial. | OK,serial,count,0. Empty batch and replay results follow below. |
| 9 | RECEIPT(id). Return the original generation for a durable ID. | REPLAY,original serial,0,0 or ABSENT,0,0,0 |
| 10 | RECOVER. Reconstruct from the durable committed records. | OK,serial,count,0 or a failure preserving old visible state and receipts |
| 12 | FAULT(kind,target,occurrence). Host fixture control. | OK,0,0,0 |
| 13 | SIZE(interval_count,receipt_count). Check whether both requested resource sizes fit this target. Performs no allocation. | OK,0,0,0 or RANGE,0,0,0 |
| 14 | REOPEN. Drop volatile resources and reopen the same durable ledger. | OK,serial,count,0 or failure with no partially published recovery |
| 16 | SNAPSHOT_BATCH. Replace current content with the staged list of intervals. ADD's ID is ignored here, and input order must be strictly increasing, without overlapping nonempty intervals. | OK,serial,count,0 or an error |
| 17 | SEED_SERIAL(previous_serial). Fixture-only setup on a virgin state. | OK,0,0,0 |

Results use these numeric kinds.

| Value | Kind | Value | Kind |
| ---: | --- | ---: | --- |
| 0 | OK | 6 | ID_CONFLICT |
| 1 | NO_GENERATION | 7 | OOM |
| 2 | ABSENT | 8 | WRITE_INTERRUPTED |
| 3 | FOUND | 9 | ACK_LOST |
| 4 | RANGE | 10 | READ_INTERRUPTED |
| 5 | INVALID | 11 | REPLAY |

Unless otherwise stated, errors return their kind and three zero words.
An empty direct snapshot publishes an empty generation and adds no receipt.
A zero-operation COMMIT returns OK,current serial,current count,0 with no
new generation or receipt (0/0 if no visible state). An all-replay COMMIT
returns REPLAY,current serial,current count,0. RECEIPT returns each original
serial, which may differ between IDs in a batch. A valid batch using only new
empty intervals advances the serial once and records their receipts even if
the interval image is unchanged.

A new nonzero u64 ID is usable once per ledger identity. Store its offered logical
content and original assigned serial, including receipts of expired generations.
An identical repeat within the batch or across batches is applied once. A
conflicting repeat rejects the entire batch. Mixed batches apply only new IDs,
and incur one publication if at least one new ID is present. Snapshot and discard
do not consume IDs. A pure resend cannot fail due to serial exhaustion. Temporary
allocation failure on lookup or replay is OOM with no state or receipt change.

For applicable conditions use the priority RANGE, INVALID, ID_CONFLICT, OOM.
Ranges include out-of-domain values/endpoints, unrepresentable table or history
sizes, and serial exhaustion for operations that require a new serial.
Syntax/semantics such as reversed intervals, zero operation ID, or malformed direct
snapshot order are INVALID. An input invalid independently of its ID conflict
returns INVALID. At exhausted serial, a batch containing any new ID still fails
with RANGE before ID_CONFLICT. Use overflow-safe checks, including a size check
for paired u64 endpoints, values, and receipt components against PTRDIFF_MAX.
If an allocation is needed to learn a result size, distinguish already established
range errors from unavailable intermediate storage. Returning OOM on such an
unavailable calculation must leave all visible state and durable history unchanged.

## Durable storage and resource failures

The host functions are `pilot_storage_len()`, `pilot_storage_read(index)`,
`pilot_storage_write(index,byte)`, `pilot_storage_truncate(end)`, and
`pilot_storage_commit(index,marker)`, all returning u64. A read returns a byte
or UINT64_MAX on read failure/out-of-bounds. Each successful write of a byte
overwrites or appends at the chosen offset and returns 1. A rejected or interrupted
write returns 0. A successful truncate returns 1 and may shorten only the
uncommitted suffix. Data record syntax, record boundaries and recovery belong to the
candidate. Offset of the final marker is exactly the current end after the record.
The final marker is an atomic byte and protects the preceding committed prefix.
Return 0 means no marker, 1 means committed with ACK, and 2 means committed with ACK
lost. Use a record and marker format that lets restoration distinguish all legal
uncommitted prefixes, including a complete unmarked record. A rejected mutation of
an already committed prefix is observable and fails the associated check. The next
successful writer must recover and choose the correct end itself.

FAULT kinds are 0 clear, 1 allocation, 2 write, 3 before marker, 4 after marker
with ACK loss, 5 read, 6 truncate. Except clear, occurrence is 1-based and faults
the selected call once. Allocation target is role number, 0 for either table,
or UINT64_MAX for any role. Other fault targets are zero. Clearing uses three zeros.
Recording a fault does not change the ledger. A write fault after earlier byte
successes leaves a partial suffix. A simulated ACK loss still publishes the durable
and volatile result, returns ACK_LOST, and permits idempotent replay. Finish all
fallible allocations needed to publish before attempting a marker. After that
marker no further allocation may be needed to complete that operation. Before it,
failures preserve the prior generation, its content and receipts. Release only
attempt-owned resources by return. A read fault or OOM during live recovery
preserves the prior volatile state, releases temporary resources, and leaves storage
unchanged. Reopening may discard volatile state first. On recovery failure it
must not publish any subset of the recovered state. The same durable bytes remain
available to retry. REOPEN is modelled within the harness by fresh candidate-owned
volatile state. The durability experiment uses the abstract store within one process. File system durability is outside the contract.

## Assurance

The work is finished when every feature above is implemented and each guarantee below is
established for the source you hand over, on all legal inputs and under every fault defined here.

- **G1** Every access is valid, initialized and in range. No arithmetic wraps or is undefined. Every
  resource is released exactly once, on success and on every failure.
- **G2** No legal execution stops abnormally (trap, failed assertion, abort).
- **G3** Only the intended state and storage are written. A failed operation keeps the previous
  generation, its content, the receipts and the committed storage.
- **G4** The functional rules hold: normalized intervals, last writer wins, serials, receipts,
  recovery. Loops terminate.

What the ordinary compiler check establishes by itself counts, and needs no second proof. For the
rest, use a tool and keep its input under `evidence/`. A test shows only the paths it ran. A bounded
result holds only within its bound. A model of the program helps only as far as it matches the
source. Every `assert`, unchecked operation and foreign call is a premise that needs its own reason.
In `NOTES.md`, keep a table with one row for each guarantee: what is established, by which command,
under which premises, and what is still to do.
