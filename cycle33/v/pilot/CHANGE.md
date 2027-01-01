# Phase 2 change

Retain exactly the previously current generation as a readable historical generation.
Queries and interval enumeration for that exact serial use its own immutable length,
bounds and values. Current and historical serials are distinct. Every successful
publication, including a direct snapshot, replaces the retained generation with
the one immediately preceding the publication, and releases the earlier retained
two tables. A failed operation preserves both generations, including the identities
and values of their resources. Empty batches, replays and errors do not expire a
historical generation. If there was no previously current generation there is
nothing to retain. DISPOSE clears both visible generations but keeps receipts.

Add opcode 11 RETIRE(generation). It durably retires only the currently retained
historical generation with that exact serial, releasing its owned tables. Return
OK,0,0,0 on success. A mismatch, zero, current serial, or no retained generation
returns INVALID and does not alter state. The current generation and all
idempotent receipts remain unchanged. For any retirement that must write, the
same pre-marker failure and post-marker ACK rules apply. Restore retained or
retired status from the durable record after REOPEN. In particular, a retirement
already committed before restart must not restore historical contents, and a
repeat of an older update returns its original receipt without making that old
generation readable again. Both phases have the same roles of the durability
interface. Preserve all prior requirements and show which proof scopes remain valid.
