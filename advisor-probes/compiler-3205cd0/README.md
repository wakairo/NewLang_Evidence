# Advisor probes at NewLang_Compiler main 3205cd0e

Inputs for the 2026-12-24 (JST) evaluation after PR #2471 and #2472. Baseline: main 0702ea79.
Build: frontend-only Release, GCC 14.2.0. `run.sh COMPILER FILE` prints the first
stopping layer, or the native exit status with -O2 and with ASan/UBSan.
Allocation failure was NOT injected; CTest was not run.

- `signatures`: the same helper (read, write, release, forward, identity) for `ptr<T>`
  with T = u8, u32, a plain struct and two self-linked structs.
- `links`: links chosen at run time, links stored by helpers, early return, aliasing.
- `others`: bound allocation results, a named borrowed Domain payload, early return.
- `musl`: the repository's `t2_fn.nl` with the insertion made conditional or its
  position chosen at run time, and with `remque` missing or aimed at the wrong node.
- `results-previous-inputs*.txt`: the 875 inputs of the seven earlier directories.

Names: `_ok` is valid and `_BAD` is invalid by the evaluator's reading of the spec.
`_DEFERRED` uses a struct member that spec section 16.4 defers. `_UNRULED` moves the
granted OneBacking out of a MATCH; whether v0 selects it has not been ruled.
A `precision` refusal of a `_BAD` file is safe but does not identify the fault. The
`ALLOCATED-DOMAIN-MISMATCH` errors on u8/u32 helpers also hit the valid files, so
they do not show that a fault was found.
Some generated files were renamed or dropped by hand after the generators ran.
