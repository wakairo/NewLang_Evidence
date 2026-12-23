# Hidden faults for the minimal CI candidate (#2461 at 87eae81c), round 1
mut.py changes one operator or condition at a random line of src/ and compares exit code, first diagnostic and C of 500 random .nl files.
383 mutants, 195 change something. sel.py draws from them with seed 4242, without looking at the candidate, and builds all in one binary that
switches on CHF=<number>. It asked for 20 and got 18 (too few of the class "false accept").
case.sh runs T's GCC examples and registrations, fc.sh and fx.sh the registered tests of the families concerned. Every run has its own copy of the build.
Result: 10 of 18 detected (2 4 6 7 8 9 10 12 16 17). Missed 1 3 5 11 13 14 15 18. Full detects all 8. The four UBSan and ASan registrations of the
candidate, run in the GCC build, do not. Not run: the candidate with a sanitizer. The control (no fault) passes.
Limits: the pool only holds faults that some .nl file shows, so it says nothing about faults that only allocation failure or a sanitizer shows.
