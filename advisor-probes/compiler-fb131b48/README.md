# Advisor probes at NewLang_Compiler main fb131b48

Inputs for the evaluation of cycle 21, 2026-12-29 UTC. Baseline: main 8df83439.
Build: Release, Clang 18, frontend only. CTest was not run. 4-core container, one check at a time in `exchange/`, 2 to 3 at once elsewhere.
Tools not copied here (`reg.py`, `regsum.py`, `collect.py`, `rt.h`) are in `compiler-8df83439/tools` of branch claude/project-thread-g185rt.

- **Track R's 40 of cycle 21** (8d3cd31c): `--check` accepts 19 -> 19 of 20, no wrong one of 20; sum 70.2 -> 27.2 s. Same three outliers as R (G07, V07, B19).
- **Earlier inputs**: 7,744 different `.nl` from Evidence branches: accepted 5,101 -> 5,112, none lost. Accepted by both: 185 -> 65 s.
- **Random changes** (`tools/fuzz.py`, gcc-14 ASan/UBSan/LSan, 1,500 calls each): 1,121 accepted ones ran without an error, 41 did not end within 3 s, 0 unsafe.
  589 of them with a compiler built with `NEWLANG_SUMMARY_ENTRIES=always`, because small programs do not take the new way by default.

## A function that can replace a heap array has no summary (`exchange/`)

PR 2606 says so ("要約を使わない関数：配列を入れ替えうる関数", `summary_body` in `src/told_call_internal.h`). Every call of such a function, and of all its callers, walks the bodies.

| program | check | result |
| --- | ---: | --- |
| R's G07 as it is | 6.3 s, 1,286 MB | accepted |
| G07, the three `replace(place, new)` become `new` | 0.18 s, 49 MB | accepted |
| R's V07 as it is | 7.6 s, 1,396 MB | refused, 4096 values |
| V07, same change | 0.22 s, 52 MB | accepted |
| `grow_4.nl`: a growing buffer, 4 levels of helpers with 3 calls each | 2.3 s, 726 MB | refused, 4096 values |
| `fixed_4.nl`: the same, but the new array is released, not put in | 0.00 s, 13 MB | accepted |

The change is to find the cause. It is not a correct program for the user (the buffer does not grow).
The baseline refuses `grow_4.nl` as well, so this is not a regression.
18 functions of G07 have the effect `Exchange` in `--audit-summaries`. 13 of R's 40 call `replace`.
B19 does not call it, so its cause is another one (#2596 says SUMMARY-PREMISE).

**V07 is not refused because a limit was changed.** G07 with the limit 16 -> 64 and nothing else (`G07_64.nl`) is accepted.
V07 with the limit back at 16 (`V07_16.nl`) is refused. V07 with any one of its five checks in `main` (`V07_only0..4.nl`) is accepted, in 1.6 to 3.2 s.
So what counts is the sum of all calls below one entry.

## What a writer with habits of C is told (`diagnostics/`)

22 single mistakes in an accepted program. The 6 missing checks: each names the comparison that is needed and an `assert`.
The 16 spellings: `a.f = x`, `&` and `const` get no hint of what to write; `'\n'` gets one that does not say how to write one character;
`seats.len` gets `seats@len`, which is wrong (`len(seats)` is right). The other 11 say what to write.
The messages are the same as at the baseline. The cases are mine, not a sample of what models write.
