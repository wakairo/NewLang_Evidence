# Advisor probes at NewLang_Compiler main 6eb45536

Inputs for the 2026-12-23 (JST) evaluation after PRs #2444, #2445 and #2446.
Build: frontend-only Release, GCC 14.2.0. `run.sh COMPILER FILE` prints the first
stopping layer, or the native exit status with -O2 and with ASan/UBSan.

- `programs/a*`: ordinary loop programs. `programs/x*`: unsafe definitions, except
  `x07`, which passes one write ref twice and is valid.
- `alias/y*`: one array or scalar passed to two write formals. `y02` is an uncalled
  definition; `y01`, `y03`, `y05` and `y06` must be rejected.
- `alias/z*`, `index/c*`: the same element write under `if`, `assert` or a loop.
- `experiment/`: a throwaway two-line change that applies the existing loop rule
  for a write at an unknown index outside a loop too. NOT a proposed patch: no
  CTest, no allocation failure paths, no review.
- `results-older-inputs.txt`: inputs of compiler-7cc4d3f and compiler-e39871c.
- `results-previous-inputs.txt`: inputs of compiler-151ddf83.

With the experiment, `--check` of the 2,369 `.nl` files under tests and examples
differs for two: p2338/array-other-length-ambiguous is accepted, and
p2338/guarded-replace stops at a later check (ASSERT-CONDITION-PROFILE).

The accepted p2338 file aborts at run time because its last two assertions expect
83 where the program writes 103. `experiment/other-length-corrected.nl` expects
103 and passes natively, with and without sanitizers.
