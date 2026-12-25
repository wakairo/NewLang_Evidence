# Advisor probes at NewLang_Compiler main 077e340f

Inputs for the 2026-12-25 evaluation of cycle 10 (PR #2501, #2504, #2505). Baseline: main 5c5ecc33.
Build: frontend-only Release, GCC 14.2.0. Generated C was run with -O2 and with ASan/UBSan. CTest was not run.
`_ok` is valid and `_BAD` is invalid by the evaluator's reading. Paths in the generators point to the original work folder.

- `results/previous-inputs-1424.txt`: inputs of the ten earlier directories. Accepted 1,069 -> 1,087, none lost, none of 191 `_BAD` accepted.
- `idioms`: 35 ordinary C buffer functions written with span parameters, one operator per expression. 16 accepted, 0 of 35 `_BAD` accepted.
  `be32`, `lut`, `leb128` use bit operators, which v0 does not have.
- `loops`: smallest loops. A loop parameter keeps a constant bound (`down_const`) but loses a bound relative to `len(s)` or a parameter
  (`down_len`, `down_param`, `keep_*`). Checking again in the loop body makes the `down` forms pass.
  `adler_no_recheck_ok.nl` is tests/p2492/adler32.nl without its check of `i > len(s)` at the loop head: refused.
- `generators/fuzz.py NEWLANGC SEED SECONDS`: random integer relations around span parameters, judged by a Python interpreter on small inputs.
  Seeds 1 and 2: 74,762 programs, 13,006 accepted, 0 accepted wrongly. With `linear_evaluated` always true, seed 2 finds 2 wrong ones in 6,681,
  so its power is low.
- `zlib-swap`: Ubuntu zlib 1.3 source with `adler32` and `adler32_z` replaced by the C generated from tests/p2492/adler32.nl and a
  hand-written boundary (end of `pank_adler.c`). zlib's own tests pass, also with ASan/UBSan. `drv.c` gives the same output for both.
