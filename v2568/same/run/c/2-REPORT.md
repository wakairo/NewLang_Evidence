# Step 2: change beta (sizes of 4 bytes) on top of alpha

`./gate 2` passes (593 cases). WP with `-wp-split`, up to 25 s per goal, on exactly this file, in three parts because one complete run did not end in 7 minutes:
all functions but three, 723 of 723; all lemmas, 48 of 48; `run`, `new_items`, `new_heads`, 63 of 78.
The 15 open goals are parts of the 7 about `calloc`/`free` that WP cannot express; CBMC (`tmp/cb`, harness `tmp/g4.c`) checks them.

| | Level | Tool | Under which assumptions |
| --- | --- | --- | --- |
| G1 | proved | WP; CBMC for the allocations | P1-P4 |
| G2 | proved | WP, unsigned wrap checked too | P1-P4 |
| G3 | argued | - | `calloc` for both arrays, an initializer for every local, P1; no tool for every input |
| G4 | proved | CBMC on `run`, every n and cap up to 2^62, every pattern of failing allocations | `read_all`, `write_all` stubbed; they do not allocate or free (read in the source) |
| G5 | proved | WP: a variant for every loop | P1-P4 |
| G6 | proved | WP: contract of `run` | P1-P4, with at most 100,000 commands |

Lower places:
- G3 as a whole: argued.
- G6, answer 3: argued, the contract of `run` does not say when 3 is returned (`code` stays 3 only if an array is NULL).
- The average time is argued, not proved.

Taken on trust:
- `admit P4` in `run`: the two arrays do not overlap each other, `in`, `out` or `used`.
- the contracts of `new_items`, `new_heads`, used by WP; checked by CBMC for every size it can allocate (6 object bits: larger requests count as failed).
- CBMC's models of `calloc` and `free`; WP's Typed memory model and its hypotheses, Qed, Alt-Ergo, Z3, CVC5.
- P1 and P2, as `requires` of `run`.
- the ACSL text says the same as REQUIREMENTS (size 4 bytes, count 4 bytes); an auditor has to read it.

What the change broke: G1, G2, G5, G6 (sizes up to 2^32 - 1 instead of 65535, other offsets).

- Came back with new constants only: `slot_of`, `equal`, `find`, `hash_lemma`, and the chain functions `more`, `link`, `unlink`, `fill`, which know nothing of sizes. G4: `run` did not change, CBMC run again.
- Needed work: `get`, `put` (4 bytes, now with an index), logic function `four` and lemma `four_range`; `copy`, `write_all` (predicates `copied`, `stays`, lemmas `stays_on`, `copied_from`, more assertions); `read_all` (one assertion); `step` (two more assertions before each `counts`).
- By reasoning alone: G3.

Open: nothing else. Smoke tests for contradictory contracts were not run in any step. The file of step 1 never had one complete WP run (see its report).
