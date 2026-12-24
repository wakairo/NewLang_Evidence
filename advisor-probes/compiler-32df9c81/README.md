# Advisor probes at NewLang_Compiler main 32df9c81

Inputs for the 2026-12-24 evaluation of cycle 8 (PR #2485, #2488). Baseline: main 3205cd0e.
Build: frontend-only Release, GCC 14.2.0. `run.sh COMPILER FILE` prints the first stopping
layer, or the native exit status with -O2 and with ASan/UBSan. Allocation failure was NOT
injected; CTest was not run.

- `results/previous-inputs-1021.txt`: the inputs of the eight earlier directories (on the
  earlier `claude/project-thread-*` branches). Native 797 -> 840, none lost, no `_BAD` accepted.
- `multi`: k nodes, each inserted or not at run time, then always removed. `_missing_BAD`
  forgets one removal.
- `seq/calls_k`: one self-contained function, which frees everything it made, called k times.
  `seq/rounds_k`: conditional insert and remove of one node, k times. `ended`: controls without
  a choice, or with a choice that changes only a value.
- `results/path_worlds.txt`: the same inputs with `PATH_WORLDS` raised to 64 and 1024 in a
  throwaway copy. Cost grows about 2 to 3 times per extra choice.
- `paths`: one choice followed by unrelated code, or repeated set-and-clear of one link.
- `size`, `size2`: scalar code without allocation, by number of `if`, call, `let`, function.
  `size/elseif_*` uses direct `else if`, which spec section 27.4 excludes: not valid v0.
- `range`: checked sums and differences. `buffer`: arrays over 16 elements, and forms that the
  spec defers (`span_param`, `array_field`, `raw_runtime_alloc`), partly copied from `v2478/recheck/caps`.

Names: `_ok` is valid and `_BAD` is invalid by the evaluator's reading of the spec (except as noted).
