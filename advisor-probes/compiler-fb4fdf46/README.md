# Advisor probes at NewLang_Compiler main fb4fdf46

Inputs for the evaluation of cycle 12 (PR #2521, #2522), 2026-12-25 UTC. Baseline: main 4be6b586.
Build: Release, GCC 14.2.0. CTest was not run. Paths in the generators point to the original work folder.

- `results/previous-inputs-1629.txt`: inputs of the twelve earlier directories (on the `claude/project-thread-*` branches).
  Accepted 1,143 -> 1,166, none lost. Ten newly accepted files are named `_BAD`; the names are wrong, the programs are safe.
  The check that was weakened in them is implied by the loop (for example `n <= i < len(d)`).
- `relabeled`: those ten as `export(c)` functions. Every length 0 to 8 with elements from four values, 87,381 inputs, runs clean
  under ASan/UBSan (`generators/relabel.py`; two of them take one fixed length).
- `entry`: 26 ordinary C buffer functions, written before any was compiled. Four were then split into one operator per expression.
  The definition is accepted for 6 at the baseline and 18 now (3 of the 12 new ones use `copy_elements`).
  Each of the 18 is also accepted at 48 calls from Pank with lengths 0, 1, 2, 5 (`generators/oldnew.py`).
- `generators/mut.py NEWLANGC SEED SECONDS OUT`: changes these functions at random, and calls what is still accepted from C 2,500 times
  under ASan/UBSan. Seeds 1 and 3: 811 accepted of 8,400, none unsafe (97 did not end and were stopped by a timer).
  Power: with the proof at `continue` removed from the compiler, seed 2 finds 24 unsafe ones among 200 accepted.
- Still refused at this main: a growing heap array carried by a loop (`HEAP-ARRAY-LOOP-PARAMETER`, compiler-4be6b586/heap/push_loop_ok).
