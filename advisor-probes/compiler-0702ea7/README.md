# Advisor probes at NewLang_Compiler main 0702ea7

Inputs for the 2026-12-24 (JST) evaluation after PR #2460. Baseline: main edda6c4c.
Build: frontend-only Release, GCC 14.2.0. `run.sh COMPILER FILE` prints the first
stopping layer, or the native exit status with -O2 and with ASan/UBSan.
Allocation failure was NOT injected; CTest was not run.

- `nodes`: pairs. `*_ok` is valid, `*_BAD` breaks one duty or one fact. They cover
  misuse of `swap` and `take`, helpers that copy, clear or swap links, links set in
  loops and arms, reuse of the same storage, and number facts after `swap`.
- `signatures`: one kind of parameter or result per file, and two loop forms.
- `results-previous-inputs*.txt`: the 814 inputs of the six earlier directories.

A `precision` diagnostic on a `_BAD` file is a safe refusal, but does not show that
the compiler identified the fault. `04_helper_condclear_ok` is valid and stops.
`generators/` has absolute paths of the session that ran it; a few files were added
or edited by hand after it ran.
