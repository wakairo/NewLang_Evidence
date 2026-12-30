# Advisor probes at NewLang_Compiler main 569d7452 (after cycle 25)

Evaluation of 2026-12-30 UTC. Baseline: main 50d290ad. Build: Release, GCC 14, frontend only, 4-core container. The scripts hold absolute paths of that container. Not reviewed by Track F.

- **Old inputs** (`results/old-new.txt`): 15,402 `.nl`/`.pank` files of the claude/ and archive/ branches: 0 lost, 47 gained.
- **Decided without the bodies of callees** (`results/needs-body.txt`): 411 of 421, 24 distinct definitions left. These include all 19 that Track M put in class A ("the language must handle"): `go_byte`, S24 x3, `linked_pair`, L3 x4, G07/V07 x10.
- **Owner sums with ptr + Allocation + LifetimeDomain** (`owner-sums/`, `controls/`, `results/probes.txt`). `00_base` is Track M's `letter_case.pank`. Accepted: arm order, a Copy field in the owner, a relay, extraction of the work into a function, closing through another function. Refused: a second variant with a payload (`01`, `03`), and a function that makes the sum (`09`, `10`, `11`, `c`, `d`, `g`), takes with `replace(slot, Vacant)` (`06`), returns an Option from the terminal (`07`), or takes a second parameter (`g3`). `b` and `j` show that a function may return the same owner, or the Domain, outside a sum.
  The source has the same limits: `nl_custody_sum_type` (one payload variant only), `custody_terminal_signature` (one parameter; unit or scalar result), `custody_replace_signature` (slot + owner).
- **A wrong definite error** (`controls/e2.nl`, also at 50d290ad): two variants that both carry a LifetimeDomain; ending the domain in each arm gives `P3-DEAD-DOMAIN` as a semantic error.
- **Owner loops** (`loops/`): three owners in one struct, and three owner slots beside a Copy struct, pass. A known variant that changes to another one in `continue` is `P14-LOOP-PRECISION`.
- **Random changes** (`tools/fz.py`): 26,500 changes of the new accepted programs; 1,048 accepted and run with GCC 14 ASan + UBSan and failed allocations: no report, no leak. `P3-INTERNAL` appears for `Some(u8)`, `Some(let)` (a reserved name as a binding); it is older than this cycle.
- **Advice by default**: of R's 657 refused originals, 64 before and 240 now. The figure of 595 with `--errors=some` in the README for 27111f44 was wrong as a target: most of it was the note "the rest of ... is not checked further". Track C found this.

## Added for the recommendations after cycle 25

- `tools/some.py`: on the same 657 refused originals, the advice on the first error is the same text by default and with `--errors=some` in 657 of 657: 240 have it, 417 do not. Of the 597 with any note under `--errors=some`, 357 have only "the rest of ... is not checked further".
- `swaps/`: exchanging two owners between loop parameters (`a`) is refused with `P14-LOOP-PRECISION`. Three ways to write a double buffer pass with GCC 14 ASan + UBSan and failed allocations: a flag that selects the roles of two fixed buffers (`b`), `replace` of the fields of a struct outside the loop with a spare (`c2`), and a function that returns the struct with the fields exchanged, outside a loop (`d`).
- The 19 definitions of class A fall in five groups: a constant returned by a function plus a guard 10 (G07 and V07 are one program before and after a change, so 5 functions), calls in a cycle 4, spans of bytes 3, a byte passed to C 1, a ref to a field of a linked node 1.
