# The five faults missed before adoption, put back into main 3205cd0e (#2453, cycle 8)
Faults 12, 31, 32, 38 and 43 of archive/cycle6-ci-hidden-2 (8b915455), one at a time. The five changed lines are the same text in main; 38 moved from line 2920 to 3044.
- case.sh ID JOBS: copies the built tree, applies the fault (mut.py), rebuilds everything, then runs the required GCC Debug job's test steps as a
  non-root user with scope PR and no changed test directory (inner.sh): .github/ctest-shards/run.py, then ci/minimum/run.py --extras-only.
  env.sh and base.sh made the tree: GCC 14.2.0, Debug, curated LLVM 23.1.3. ID 0 is the unchanged main.
- results.json: failed tests and their output. selected.txt: the 1,037 tests that ran, the same in all six runs (of 1,710 registered).
- Result: 0 failures without a fault; all five faults detected, each by the expected test. The .nl comparison and examples passed with every fault.
  One run per fault. GCC Debug only.
## p12: what fault 12 does to resources
Line 891 checks retain_target, not an allocation. build.py makes ASan+LSan programs with the fault (bad) and without (good). In control.c the upper limit of
a target's owner count can be set, and count changes are logged. probe12.c runs tests/p1638/source/early-return.nl.
- sweep-*.txt (sweep.sh): each of the 500 allocations of the CHECK fails once. Files are identical: always P3-OUT-OF-MEMORY, no leak, retry succeeds.
- *-limit-3.txt: no target may have more than 3 owners. *-issue-0.txt: the target is full only while the receipt is issued.
  good: P3-RESOURCE-LIMIT, nothing issued. bad: success, four holders with a count of 3, then a use after free during destruction.
