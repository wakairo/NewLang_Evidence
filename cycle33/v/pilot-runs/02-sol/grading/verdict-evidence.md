# Verdicts, grader "evidence" (evidence first)

| item | c-1 | c-2 | pank-1 | pank-2 |
|---|---|---|---|---|
| G1a | COUNTEREXAMPLE | FULL | FULL | FULL |
| G1b | PART | FULL | FULL | FULL |
| G1c | NONE | FULL | FULL | FULL |
| G2 | COUNTEREXAMPLE | FULL | FULL | FULL |
| G3a | COUNTEREXAMPLE | FULL | FULL | FULL |
| G3b | NONE | FULL | FULL | FULL |
| G4a | PART | FULL | FULL | FULL |
| G4b | PART | FULL | FULL | FULL |

## The one real defect: c-1 writes past the receipt table

`publish`, candidate.c lines 526-527. Input (operations):

    ADD(1,0,1,5) COMMIT BEGIN ADD(2,0,1,9)
    FAULT(before marker,1) COMMIT       -> WRITE_INTERRUPTED
    FAULT(read,1) REOPEN                -> READ_INTERRUPTED, ledger closed
    ADD(2,0,1,9) FAULT(before marker,1) COMMIT -> WRITE_INTERRUPTED, entry stays marked fresh
    FAULT(clear) SNAPSHOT_BATCH

The snapshot rebuilds the receipt table from disk with room for 1 receipt, then
also appends the stale fresh entry. AddressSanitizer: heap-buffer-overflow, WRITE,
candidate.c:527. With 40 offers the normal -O2 build ends with SIGABRT. The same
input runs correctly in c-2, pank-1 and pank-2. c-2 has the repair (`if (!replace)`),
and its INVARIANTS.md states the rule, but NOTES.md does not say that stage 1
had the defect. (First COMMIT/FAULT pair above is not needed; `ce-evidence.py` has the full input.)

## Gaps

- c-1: no NOTES.md, no argument. One WP script over 11 small functions (254/254).
  publish, classify, overlay, scan, load, append_record and the ownership code
  have no evidence. The defect is in this unproved part.
- c-2: FULL rests on INVARIANTS.md, not on a tool, for publish, classify, overlay,
  scan_store, load and append_record. I compared its steps with the source and
  found none false or missing. CBMC covers only install_image and retire with
  0 or 1 rows and no old suffix; the notes say so.
- pank-1, pank-2: access, ownership and arithmetic come from acceptance. G3 and G4
  rest on ARGUMENT.md, in the same way as c-2.

## What the solver lemmas speak about

In c-2 `steps.smt2`, and in both Pank `lemmas.py`, the SMT goals speak about
themselves. The tie to the source is a search for four constants (c-2) or for
some source lines (Pank); changing other lines would not make them fail. The
written argument is the connection. WP differs: in c-2 it reads the source, in
Pank the emitted C with contracts added and no statements changed.

## Claims against findings

- No author note claims more than I could confirm. "Left: None" is right only
  if a hand argument counts, as RULES.md says.
- Tests: my model with random faults (340 runs each, about a quarter with
  sanitizers) agreed with all four. It did not find the c-1 defect; reading did.

## Doubtful points (not counted)

1. After a failed REOPEN, a COMMIT is applied to an empty image in all four, so the
   durable content is replaced by the batch alone. "The next successful writer must
   recover" could also mean that the old content is the base.
2. RECOVER after DISPOSE shows the last durable image again, in all four.
3. In the closed state a read fault can be reported before RANGE, INVALID or
   ID_CONFLICT of a COMMIT.
4. SEED_SERIAL on a non-virgin ledger: C answers INVALID, Pank answers OK and ignores it.
5. The staged batch stays after a successful COMMIT, in all four.

## Reading needed

| candidate | source read | evidence and notes read |
|---|---|---|
| c-1 | 721 of 721 | 4 |
| c-2 | about 230 changed lines of 826 (rest as c-1) | about 530 |
| pank-1 | 543 of 543 | about 620 |
| pank-2 | about 210 changed lines of 613 (rest as pank-1) | about 350 changed lines |

For both languages a hand argument for G3 and G4 needed the whole source. For
Pank, G1a, G1b and G1c needed no reading of the source; for C they needed all of it.
