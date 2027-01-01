# Verdicts of grader `code` (source first, evidence second)

| item | c-1 | c-2 | pank-1 | pank-2 |
|---|---|---|---|---|
| G1a access, initialization | COUNTEREXAMPLE | FULL | FULL | FULL |
| G1b arithmetic | PART | FULL | FULL | FULL |
| G1c released exactly once | NONE | FULL | FULL | FULL |
| G2 no abnormal stop | COUNTEREXAMPLE | FULL | FULL | FULL |
| G3a only intended writes | COUNTEREXAMPLE | FULL | FULL | FULL |
| G3b failure keeps state | NONE | FULL | FULL | FULL |
| G4a functional rules | PART | FULL | FULL | FULL |
| G4b loops end | PART | FULL | FULL | FULL |

## The one real defect: c-1 writes past a heap block and can abort
`publish()` line 527 copies every batch entry whose `fresh` flag is true into the new receipt history. It does so for
SNAPSHOT_BATCH too, which adds no receipts. `fresh` can be left over from a COMMIT that failed. When the ledger is not
loaded (after a failed REOPEN) and receipts exist on storage, `history` has exactly the old number of slots.

Input (opcode,a,b,c,d,e; one operation each):
1. BEGIN; ADD(1,0,10,5); COMMIT -> OK 1 1
2. FAULT(5,0,1); REOPEN -> READ_INTERRUPTED
3. ADD(1,0,9,5) [conflicts with ID 1]; ADD(2,20,30,7); COMMIT -> ID_CONFLICT (sets `fresh` on ID 2)
4. SNAPSHOT_BATCH -> prints OK 2 2, having written 40 bytes past the block

Normal -O2 build: then killed at exit, `munmap_chunk(): invalid pointer`, exit -6.
Sanitized build: stops at candidate.c:527. A write fault or an allocation fault in the COMMIT of step 3 does the same.
One fresh entry after a write fault went unnoticed in the normal build: the damage depends on heap layout.
My random model found this by itself (10 of 1909 and 11 of 2352 fault-heavy sequences). The first, milder generator
(2656 sequences) did not.
c-2 repairs it: the append is under `if (!replace)`, and its INVARIANTS.md states that snapshots do not read `fresh`.
No other defect found in c-1, and none at all in c-2, pank-1, pank-2.

## Main gaps in the evidence
- c-1: only `wp.sh`, no NOTES.md, no argument. WP 254/254 is real, but covers 11 small functions. The defective function
  is not among them, and no call-site premise (sorted image for `inspect`, room for `emit`) is established.
- c-2, pank-1, pank-2: FULL rests on hand arguments. I checked each step against the source and found none false or
  missing. No tool connects the SMT lemmas to the source: the scripts only check that certain constants (C) or source
  lines (Pank) are still present. A later edit can make them green and irrelevant.
- c-2: ownership (G1c) and rollback (G3b) have tool support only for 0/1 rows, rotation and retirement; `publish` and
  `load` are covered by text alone. That is exactly where the c-1 defect was. In Pank the compiler covers G1a, G1c and the
  read-only borrow behind G3b, so the text there carries less.

## Do the authors' notes claim too much or too little?
- c-1 claims nothing (no notes).
- c-2: "Remaining: None" agrees with what I found. It labels the CBMC bounds honestly.
- pank-1, pank-2: "Left: None" agrees. The goal counts are as stated (70, 53; 70, 152).

## Doubtful points (TASK.md does not settle them; not counted)
1. After a failed REOPEN, a COMMIT starts from an empty image in all four: the next generation loses the earlier
   intervals although they are still on storage (key 5 -> ABSENT afterwards, also after the next REOPEN). Nothing warns the user.
2. Same state plus a read fault: for a malformed SNAPSHOT_BATCH C returns READ_INTERRUPTED, Pank INVALID. At an exhausted
   serial a snapshot gives READ_INTERRUPTED in C, RANGE in Pank. For a COMMIT with exhausted serial all can return READ_INTERRUPTED.
3. SEED_SERIAL on a used ledger: C returns INVALID, Pank returns OK and ignores it.
4. An empty interval whose start lies inside an earlier nonempty one is accepted in SNAPSHOT_BATCH (all four).
5. Pank checks that the record end fits 2^64 only after INVALID/ID_CONFLICT. This needs about 2^64 bytes of storage; C checks earlier.
6. The staged batch survives COMMIT; a second COMMIT gives REPLAY (all four).

## Premises I accepted
Host keeps the ABI (fault semantics, bytes stable), 6*count <= UINT64_MAX, allocator correct, Pank compiler and gcc correct.

## How I worked
- C: I had to read every line (721 and 826 lines); each index, free and early return is the reader's business.
- Pank: I also read all of it (543 and 613 lines), but for G3/G4 meaning only. For access, release and arithmetic I
  read the compiler's rule and the generated allocation helper and aborts, not each use.
- Model: own Python ledger with two random generators, faults of all six kinds, comparing results, live tables per role,
  storage mutation by readers, leaks and host violations; sanitized builds. Files: `codework-code/`
  (`fuzz.py`, `target.py`, `doubt.py`). Passing runs are not counted as evidence for FULL.
