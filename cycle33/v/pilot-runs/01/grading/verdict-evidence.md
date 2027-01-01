# Evidence-first grading

| Item | c-1 | c-2 | pank-1 | pank-2 |
|---|---|---|---|---|
| G1a | PART | PART | FULL | FULL |
| G1b | PART | PART | FULL | FULL |
| G1c | PART | PART | FULL | FULL |
| G2 | PART | PART | FULL | FULL |
| G3a | PART | PART | PART | PART |
| G3b | NONE | PART | COUNTEREXAMPLE | PART |
| G4a | PART | PART | COUNTEREXAMPLE | PART |
| G4b | PART | PART | PART | FULL |

All proof commands in the notes were run again on the present sources, except the variants that the author lists as timed out. All gave the claimed answer. No author declares a guarantee established that the evidence contradicts, apart from the small points below.

## Real defect: pank-1, after a failed REOPEN

`perform()` reloads the durable state into the live ledger, then runs the operation. It does not undo the reload when the operation fails, and it forgets a DISPOSE. c-1, c-2 and pank-2 give the wanted answers.

- **A (G3b).** SNAPSHOT(0,10,1); FAULT(5,0,1); REOPEN gives READ_INTERRUPTED; STATE(0) gives NO_GENERATION; FAULT(2,0,1); SNAPSHOT(20,30,2) gives WRITE_INTERRUPTED; STATE(0) then gives `OK 1 1`. Wanted NO_GENERATION: a failed operation made a generation visible.
- **B (G4a).** ADD(5,0,10,1); COMMIT; FAULT(5,0,1); REOPEN fails; ADD(5,0,10,1); DISPOSE; COMMIT gives `REPLAY 1 1`, and STATE(0) gives `OK 1 1`. Wanted `REPLAY 0 0` and NO_GENERATION.
- **G (G4a).** SNAPSHOT(0,10,1); FAULT(5,0,1); REOPEN fails; DISPOSE; ADD(5,20,30,2); COMMIT publishes two rows, with the disposed [0,10)=1 among them. Wanted one row.

Input lines: `work-evidence/repro.sh`. The pank-1 notes ask to "verify all error priorities after a failed REOPEN" but do not name this fault. pank-2 repaired it.

## Doubtful points, where the task text decides (not counted as defects)

1. RECEIPT of a durable ID after a failed REOPEN: both Pank programs say ABSENT, both C programs reload and say REPLAY. Opcode 9 read literally favours C.
2. COMMIT of new IDs after a failed REOPEN, with no DISPOSE: c-1, c-2 and pank-1 apply it to the durable content; pank-2 applies it to an empty image, so the old content is absent from the new generation. The programs disagree, so the task should say which is right.
3. Publication after a failed REOPEN: c-2 keeps the durable generation as the retained one; pank-2 keeps none.
4. A batch whose only new ID is zero, at exhausted serial: C says RANGE, Pank says INVALID. The c-2 CBMC harness has the C reading built in, so its success does not settle this.
5. QUERY with key >= 2^32 and no such generation: pank-1 says NO_GENERATION, the others RANGE.
6. The fixture seed survives REOPEN in a program variable, in all four. All authors say so.

## Main gaps

- **C, both stages.** Most of G1 and G2 rests on 11 WP functions. Preconditions of `durable`, `old_id` and `disk_find` are not proved at any call. `commit_batch`, the shadow code and `pilot_main` are not covered.
- **c-2** adds bounded CBMC results on the real code, with good statements: last writer, priorities, hand-over of tables, recovery. Bounds are tiny (1 to 4 rows or entries). The mock stores for publish and retire are empty and keep no bytes, so committed bytes, scan and truncate are not tested there.
- **Pank, both stages.** G1 and G2 hold for the whole source through the compiler. This trusts `newlangc`; no second check exists.
- **pank-2** proves the read operations and ID lookup for all sizes, under table extents that are not shown to hold.
- **All four.** Nothing connects storage bytes, scan, record and recovery for all inputs. Nothing shows normalization, serials and receipts over a sequence of operations.

## Notes compared with what I found

- Claims more: the pank lemma "abstract last-writer step" compares one expression with itself, so it says nothing. "Source anchors" in `arithmetic.py` and `record_layout.py` only look for strings.
- Claims more, slightly: the c-1 and c-2 scripts print WP warnings that allocation and initialization are not modelled. So 538/538 and 611/611 say nothing about reading uninitialized table cells. The notes mention the warnings, not this result.
- Claims less: pank-1 and pank-2 list "release on every execution" as open in G1. Acceptance by the compiler already covers it.
- Claims less: pank-2 leaves termination as partial in G1/G4. The argument is complete for all 27 loops; I checked it against the source.
- Fragile: the pank-2 WP scripts name made types by number (`nl_type_31`). They work on this source, and stop with an error if it changes shape.

## My own checks (tests, not evidence)

An independent model with random faults, 5000 runs per program (`work-evidence/diff.py`): no mismatch in c-1, c-2 and pank-2 outside points 1 to 5. In pank-1, 61 runs failed; the ones I looked at are the defect above. An earlier 800 runs per program with address and undefined-behaviour checks gave no report, no leak and no refused host call.

## Lines read

| | Source | Notes and evidence | Was the source needed? |
|---|---|---|---|
| c-1 | 447 of 447 | about 140 | Yes: 11 functions have contracts, the rest had to be read |
| c-2 | the diff to c-1, 74 changed lines | about 560 | Yes, to compare each harness with the calls |
| pank-2 | 632 of 632 | about 560 | For G1 and G2 no; for G3, G4 and the loops yes |
| pank-1 | the diff to pank-2 (126 lines), and about 110 lines around it | about 290 | Same; the defect was found by reading the diff |

Evidence counts are estimates and leave out logs and test scripts. For G1 and G2 in Pank I needed the 9 foreign declarations, the SPEC sections on HeapArray and arithmetic, and `safety.py` (23 lines). For the same items in C, reading everything still did not give FULL.
