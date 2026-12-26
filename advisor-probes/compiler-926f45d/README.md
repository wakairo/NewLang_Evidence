# Advisor probes at NewLang_Compiler main 926f45d

Inputs for the evaluation of cycle 13 (PR #2530, #2532), 2026-12-26 UTC. Baseline: main fb4fdf46.
Build: Release, GCC 14.2.0, frontend only. CTest was not run. Paths in the generators point to the work folder.

- `results/previous-inputs-1665.txt`: inputs of the thirteen earlier directories. Accepted 1,166 -> 1,169, none lost, no generated C changed.
  `ring_push_BAD` is newly accepted; its label is wrong (the weakened check is implied).
- `results/previous-26.txt`: the 26 ordinary buffer functions of cycle 12. Definition accepted 18 -> 23; each of the 23 also at 48 calls.
- `generators/ren.py`: every accepted earlier program with `main` renamed (a unit without an entry), and with an unrelated function added.
  Renamed: refused 440 of 1,169 at the baseline, 0 of 1,172 now. Unrelated function: 0 refused at both.
- `functions`, `results/functions-27.txt`: 20 new functions (10 with one loop, 10 with a loop in a loop), then 2 variants with `>=` for `==`
  and 5 with the inner loop in a helper. Six of the 20 were split into simpler expressions after the first run.
  Accepted now: 8 of 10 single, 0 of 10 nested, 5 of 5 with the helper. `i == len(s)` as the end test is refused, `i >= len(s)` is accepted.
- `results/mutation.txt` (seeds 11, 21, 22): 2,600 changed functions, 456 accepted, each called 2,500 times from C under ASan/UBSan:
  none unsafe, 60 did not end and were stopped by a timer.
  Power: with the proof at `continue` removed from the compiler, 25 of 178 accepted are found unsafe.
- `generators/nest.py`: loops in loops among V's sampled C functions (v2478/weights): zlib 5 of 50, sqlite 2 of 50 (19 and 14 have a loop).
  curl and musl were not counted.
