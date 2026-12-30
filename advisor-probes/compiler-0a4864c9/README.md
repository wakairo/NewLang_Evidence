# Advisor probes at NewLang_Compiler main 0a4864c9 (after cycle 27)

Evaluation of 2026-12-30 UTC. Baseline: main c7881021. Release build, GCC 14.2, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F.

- **The fixed 18 pairs**: `ptr` side 18 of 18 (was 6), `HeapArray` side 17 of 18. Confirmed.
- **Held-out programs** (`held-out/h*`): 18 ordinary programs written before their result was seen. 12 pass with a `HeapArray` owner. With a `ptr` + `Allocation` + `LifetimeDomain` owner, 4 of those 12 pass (1 before cycle 27). `h04`, `h09`, `h10`, `h15` choose between different origins and `h08` nests owner structs, so the spec may defer them; Track M has not ruled. Without those five: 4 of 7. `h06` and `h11` had a syntax slip of mine and were corrected once; `h11` stays invalid and is not counted.
- **Separations** (`held-out/m*`, `follow-up/p*`): written after seeing the refusals, to isolate the cause. All pass with `HeapArray`. Not a sample.
- **Internal error** (`unentered-arm/u1*`, `u2*`): a sum known to be empty; the arm that is not entered passes its owner to a function. `P3-INTERNAL` on this main, `CUSTODY-TERMINAL-ACTUAL` before. Valid with `HeapArray`. Six old inputs changed from an ordinary refusal to `P3-INTERNAL` too (`results/changed-inputs.txt`, lines `INT`). The exit code is 3 and no C is written.
- **Old inputs**: 18,793 files (15,702 from this repository, the rest from the compiler's tests): 0 lost, 76 gained, 6 time out at 6 s on both.
- **Random changes** (`tools/fz27.py`, seeds 27-29): 4,100 changes, 232 accepted and run with ASan + UBSan and failed allocations: no report, no leak.
- **Owners not yet known to exist, held at once** (`tools/sc.py`): with `ptr`, 1 to 12 pass, in at most 27 ms.

## Added for the recommendations after cycle 27

- `summaries/`, `results/summaries.txt` (`--trace-definition-proofs`): functions that return one of two `HeapArray` owners. `A_choose` and `B_grow`: the caller is decided by the summary alone. `B2_len`: the caller then reads index 2 of the returned array (length 4 or 8). The summary does not carry enough, and the body is needed. `B4_len_if_ok` (index 6 only when the new array was made) and `A2_param_known` (which owner is known from a constant argument) are refused with the body too. `B3_BAD_len` is wrong and refused. No ruling says whether B4 and A2 are above the floor.
