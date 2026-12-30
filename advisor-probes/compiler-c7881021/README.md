# Advisor probes at NewLang_Compiler main c7881021 (after cycle 26)

Evaluation of 2026-12-30 UTC. Baseline: main 569d7452. Release build, GCC 14.2, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F.

- **Old inputs** (`results/old-new.txt`): 15,517 inputs, 0 lost, 32 gained. Advice on the first error of R's 657 refused originals: 240 before, 240 now.
- **Owner sums** (`own/`, `heap/`, `results/probes.txt`): the same 18 ordinary programs around a function that can fail to allocate. The owner is `ptr` + `Allocation` + `LifetimeDomain` in `own/` and a `HeapArray` in `heap/`. Accepted: 6 of 18 and 17 of 18. `90`-`92` are wrong programs; all are refused.
  The source shows the same conditions: `fresh_custody_frame` in `semantic_check.c` needs no other undecided owner sum, no payload in the failure variant, no loop and no open source loan; the consumer must be a function with that one parameter.
- **Random changes** (`tools/fz26.py`, seeds 26-28): 16,000 changes, 813 accepted and run with ASan + UBSan and failed allocations: no report, no leak.
- **Growth** (`terra-scaling/`): `hash.nl` is the table of R's `good/G10.nl` (cycle 21) with a C export; `scan.nl` differs only in a constant hash. For 10 times the names, instrumented calls grow 10 times and about 98 times. Both pass `--check`. So a linear way to group names can be written with ordinary proofs. This does not say why the author of the two Terra programs chose otherwise.

## Added for the recommendations after cycle 26

- `results/owners-alive.txt` (`tools/scale.py`): owners whose allocation result is not yet known, alive at the same time. With `HeapArray`, 1 to 12 of them pass, in at most 13 ms. With `ptr` + `Allocation` + `LifetimeDomain`, 1 passes and 2 are refused; 16 one after another pass in 35 ms. The first line contains the start-up cost; the memory column has a floor of about 13 MB from the measuring process.
- `check-accepts-c17-refuses.nl`: Track F's `actual-runtime-unknown.nl`. `--check` ends with 0, `--emit-c17-to` with 3 (`P13-JOIN-PRECISION`).
