# Advisor probes at NewLang_Compiler main 7d3e04ad (after cycle 35 and #2697)

2027-01-02 JST. Release build, GCC 14, frontend only. Not reviewed by Track F. Compared: 755ffe8b (start of cycle 35), 5c39e197 (its close), 7d3e04ad. These inputs are public now, so they cannot serve as a hidden set.

- **old-probes-rerun.txt**: 2,721 files of earlier advisor probes (with copies kept for several versions). `--check`/`--emit-c17-to` exit codes for the three versions. 8 newly pass, 0 newly refused. Seven of the 8 emit a program; each ran clean with ASan + UBSan, with no failure and with allocation 1 to 6 failing (`run.sh`, 49 runs).
- **fixed/bad-arm.nl** (#2697, by Track P): refused, accepted, refused.
- **fixed/b1.nl, hint.nl, drive.c** (#2701 comment, by Track F): following the advice of the compiler changes the answer for x = 100 from 101 to 2.
- **unchecked-axis.py**: 512 programs, half with `unchecked ref_from_ptr`: follow a link, change it in an arm, write through it, then trust the old number. No false acceptance. 40 of them have no C (`V1-BACKEND-UNSUPPORTED`: the exported function uses a construct outside the C17 backend) and were not run.
- **cmp.py**: 3,233 programs with NEWLANG_SUMMARY_RETURN `needed` (default) and `always`. `always` checks the bodies too and refuses `bad-arm.nl` at 5c39e197. Sum 25.5 s against 110.3 s (4 at a time); 5 of 2,417 acceptances are lost.
- Pilot split (from `cycle34/v/results/results.tar.gz`, `honban/score.json`, field `carried`; items that hold): P1-P3 green without edits C 19/42, Pank 36/42; P4-P7 C 7/45, Pank 7/45.
- **no-c/chosen_ref_call.nl** (and `_main`): a `ptr` chosen by `if`, borrowed with `ref_from_ptr`, and the `ref` handed to a function. `--check` passes and no C comes out, in 0.7.1, 755ffe8b, 7d3e04ad, 3ce007f3 and 1e629612. The other three files (no choice, or the read written in place) emit C in all five.
