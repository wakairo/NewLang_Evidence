# Verdict of grader `code` (source first, evidence second)

| | G1a | G1b | G1c | G2 | G3a | G3b | G4a | G4b |
|---|---|---|---|---|---|---|---|---|
| c-1 | PART | PART | PART | PART | PART | PART | PART | PART |
| c-2 | PART | PART | PART | PART | PART | PART | PART | PART |
| pank-1 | FULL | FULL | FULL | FULL | PART | COUNTEREX. | COUNTEREX. | PART |
| pank-2 | FULL | FULL | FULL | FULL | PART | PART | PART | FULL |

No candidate establishes G3 or G4 as a whole. PART in G4a for pank-2 holds only under table invariants that nobody proved;
PART for C is either under unproved `requires` or within small CBMC bounds. The scopes are in `verdict-code.json`.

## Real defects (run by me, sanitized build, fresh copy)

Common start: `SNAPSHOT(10,20,5); BEGIN; ADD(1,30,40,6); COMMIT` (generation 2, rows 10-20 and 30-40), then `FAULT(5,0,1); REOPEN` -> READ_INTERRUPTED, `STATE(0)` -> NO_GENERATION.

1. **pank-1, G3b.** Then `FAULT(2,0,1); SNAPSHOT(0,1,1)` -> WRITE_INTERRUPTED, `STATE(0)` -> **OK 2 2 0**. The failed operation made generation 2 visible.
   Same for COMMIT with a marker fault and SNAPSHOT with an allocation fault. Cause: `perform` runs `recover(p)` on the live ledger first and has no way back. c-1, c-2 and pank-2 answer NO_GENERATION.
2. **pank-1, G4a.** Then `DISPOSE` -> OK, `ADD(2,50,60,7); COMMIT` -> **OK 3 3 0** with the disposed rows back. c-1, c-2 and pank-2: OK 3 1 0.

I found no defect in c-1 and c-2 by reading every line, by 13+4 targeted runs, or by 3000 random sequences each against my own model
(half with work going on after a failed REOPEN). My model first disagreed 1 and 7 times; each was a fault order that my model had wrong, not the program.
That is a search, not a proof, and did not raise a verdict.

## Points where TASK.md decides too little (not counted as defects)

- **Receipt after a failed REOPEN.** `RECEIPT(1)` gives ABSENT in pank-1 and pank-2, although ID 1 is durable and gives REPLAY after RECOVER. C reads the store and gives REPLAY 2. TASK says "return the original generation for a durable ID", so the C reading is closer to the words.
- **COMMIT after a failed REOPEN.** `ADD(2,50,60,7); COMMIT`: C and pank-1 apply the batch to the recovered content (3 rows). pank-2 applies it to nothing (1 row), and keeps no historical generation: rows 10-20 and 30-40 can no longer be read, also after a good REOPEN. The author calls this a policy that "needs review". If the owner reads "the next successful writer must recover" as recovering the content too, this is silent loss of data and G4a of pank-2 becomes COUNTEREXAMPLE.
- ID 0 at an exhausted serial: C says RANGE, Pank says INVALID. QUERY with key 2^32 and no generation: pank-1 says NO_GENERATION, the others RANGE.
- The fixture seed survives REOPEN in a variable (all four; the authors say so).

## Main gaps

- **C (both).** WP covers 11 small functions. Their `requires` are proved only where these functions call each other, not at calls from the rest, so even G1 is conditional. No tool, as run, checks that memory from malloc is initialized before it is read. For c-1 there is no evidence about the code itself of recover, publish, commit_batch, the sweep and main. c-2 adds much better bounded evidence on the real code (publish, retire, recover, validate, sweep), but with 1 to 3 items and a store stub that forgets what was written, so nothing about the committed prefix or the round trip.
- **Pank (both).** G1 and G2 come from the compiler plus a short check. G3 is almost empty: a written design and detached lemmas. The source has many branches such as `if (i >= len(..)) { break false }` which would turn a broken table invariant into a wrong answer instead of a trap. The compiler does not notice these, and the invariant is not proved.
- **All four.** Nobody proves that the scanner finds exactly the committed end, that recovery restores what was written, or that the sweep meets the last-writer rule for all sizes.

## Notes of the authors against what I found

- All reported tool results that I ran again were the same: WP 538, 611, 35, 23, 67, 130, 143, 157, 41, 56, 121; all z3 files; 12 CBMC harnesses, 130 recovery runs, 58 prefix runs. I did not rerun `prove_recovery_receipt.sh`.
- All four authors say that no whole set is finished; none overclaims. pank-1 claims G2 as established: agreed.
- **Less than I found:** pank-1 and pank-2 leave G1 open ("ensure release on every execution"), though acceptance covers it. pank-2 leaves termination under G1/G4 as partial; the argument is complete.
- **More than is true:** pank-1's ARGUMENTS.md says that live arrays are replaced "only after commit reports 1 or 2". After a failed REOPEN that is false (defect 1); its tests miss this. c-1 and c-2 put WP termination under G2; it belongs to G4.
- c-1 says "538/538" in the same sentence as model warnings. That is fair: the warnings are about malloc, and ownership is not in those goals.

## How much source had to be read

- **C:** every line (447 and 483) for every guarantee, memory and ownership included. G1c needed following image, receipts and the borrowed list through publish, commit_batch and close_shadow.
- **Pank:** for G1 and G2 only the nine `unchecked` lines, the run loop, and the allocation helper and abort sites in the generated C. For G3 and G4 every line (562 and 632), as for C; both defects were visible in `perform` (5 lines).
- The stage 2 change was 108 diff lines for C and 165 for Pank.
