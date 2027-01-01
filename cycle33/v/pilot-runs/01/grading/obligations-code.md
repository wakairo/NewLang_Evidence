# Obligations written from source and task, before NOTES/evidence

Premises about the host (from TASK/driver, none provable from a candidate): control before anything else; storage_len stable between mutations;
read(i<len) is a byte or UINT64_MAX on fault; write 0/1; truncate 0/1; commit 0/1/2; len far below 2^64; get(k) valid for k<1+6*count; zero-size allocation rules;
malloc returns fresh memory or NULL; no re-entry; role tag always followed by exactly one allocation.

## Both languages
H1 every read64/word_at position < committed length (so a normal read never looks like a fault). Needs: recovered lengths were written by this program (format invariant).
H2 scan: pos strictly grows, ends at the last marker; an unmarked suffix (every prefix, and the complete record without marker) is rejected because record length points at or past len.
H3 writer: length field == bytes written; commit index == end; writes only at >= end of committed prefix; truncate only to that end.
H4 writer/reader round trip: recover(durable(S)) == S (bounds, values, receipts, serial; stage 2: history and its serial or 'none').
A1 alloc: each allocation failure path frees what was made before it, leaves live fields; zero sizes make no allocation or tolerate NULL; no allocation after marker.
A2 count/size arithmetic: n*16, n*4, r*40 <= PTRDIFF_MAX; record length sum does not wrap; nr+fresh does not wrap.
A3 two-pass builder (C): pass 2 writes exactly the count of pass 1. Pank: rows capacity 2*(old+n) is enough (else silent truncation by `break n`), and the silent `else {unit}`/`break unit` guards are never taken.
F1 failure atomicity of publish for every code {1,8,16,(11)}: each early return before the marker leaves image, receipts, serial, visible, history, batch as before, ALSO in the state after a failed REOPEN (needs_recovery): implicit reload must not become visible when the operation then fails.
F2 after marker (1 or 2) everything is swapped, no allocation, old tables released once; stage 2: previous current becomes history, older history released.
F3 failed RECOVER: nothing changed. Failed REOPEN: nothing visible, staged list dropped, serial/seed right on next writer.
F4 DISPOSE after failed REOPEN must still count as a discard for the next COMMIT. RECEIPT after failed REOPEN: durable ids.
P1 priority RANGE > INVALID > CONFLICT > OOM in normal and in needs_recovery path; exhausted serial only with a new id; replay free of serial.
R1 normalization: output sorted, disjoint, coalesced; last writer wins among fresh; replays not applied; only first occurrence of a repeated id applied.
R2 serial +1 exactly once per marker; receipts appended once per new id with the new serial.
R3 QUERY/STATE/INTERVAL/RECEIPT lookups. Stage 2: selection of history; RETIRE exact serial only, durable.
L1 loops end: list walks (acyclic list: tail->next=p with p fresh), `for(;;)`/next boundary (strictly growing boundary <= 2^32), `earlier`/`q!=p` walks (p is in the list), scan (+>=41), counters.

## C only (the compiler gives nothing)
C1 valid pointers: bounds has 2n, values n, receipts nr; list nodes live; `fresh` set by validate before use; `1+op*6+j` no wrap; pass-2 index count-1 >= 0.
C2 no leak/double free in publish / commit_batch / close_shadow (ownership moves image by struct copy + memset; receipts pointer shared with *t when replace_receipts=0; free(r) in commit_batch only when not handed over; break out of case 1/8 after failed open_shadow leaves the shadow empty).
C3 memcpy with nr 0 avoided.

## Pank only
K1 acceptance covers access, init, arithmetic, release. Still needed: abort sites in the generated C unreachable; try_heap_array(0) never fails nor calls the host (used before first control, after the marker, and in dispose where None => unit would silently keep the old table).
K2 defensive branches that return a wrong answer rather than trap need a representation invariant: count<=len(values), 2*count==len(bounds), hcount<=len(history), used<=len(staged).

## Suspected defects from the source, to run
D1 pank-1 perform: failed REOPEN, then SNAPSHOT/COMMIT that fails (write, marker, OOM): recover() already stored the old state as visible -> failed op changes visible state (F1).
D2 pank-1: failed REOPEN, DISPOSE, COMMIT: the discarded image comes back under the batch (F4).
D3 pank-1 and pank-2: failed REOPEN, RECEIPT(durable id) -> ABSENT (F4).
D4 pank-2 perform: failed REOPEN, COMMIT: forget_views before publishing -> old content not under the batch, not retained; C builds on the recovered content. Meaning of TASK disputed.
D5 pank-1 QUERY key>=2^32 with no generation -> NO_GENERATION before RANGE (pank-2 and C: RANGE).
C candidates: no suspect found in reading.
