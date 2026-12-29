# Advisor probes at NewLang_Compiler main ec0fd296 (cycle 22, still open)

Inputs for the evaluation of 2026-12-29 UTC. Baseline: main fb131b48.
Build: Release, Clang 18, frontend only. 4-core container. The full CTest was not run.

- **main fb131b48 -> ec0fd296**: Track R's 40 of cycle 21: 19 -> 19 accepted, same diagnostics, 27.2 -> 27.7 s. 1,873 earlier inputs: none lost, 9 gained (all `LOCAL-LOAN-PROFILE`).

## A summary for functions that replace a heap array (`exchange-summary.patch`)

An experiment, not a candidate for main. `summary_body` gives no body to a function with the effect `Exchange`, so every call of it and of its callers walks the bodies.
The patch lets the call take that effect: the array must be idle (`heap_array_idle`, the rule that recursion already uses), and then nothing is known of the new one.

| program | main | with the patch |
| --- | --- | --- |
| R's V07, unchanged | refused, 4096 values, 7.6 s, 1,395 MB | accepted, 0.19 s, 59 MB |
| R's G07, unchanged | 6.5 s, 1,286 MB | 0.21 s, 56 MB |
| `grow_4.nl`, `grow_6.nl` (cycle 21 probes) | refused | accepted, 0.01 s |
| R's B19 | refused, 6.9 s | refused, same diagnostic, 6.4 s (another cause) |
| R's 40 | 19 of 20 right ones, 27 s | 20 of 20, 0 of 20 wrong ones, 14 s |

V07: `--emit-c17-to`, then GCC 14 `-O0`, `-O2` and ASan + UBSan: exit 0, 18 allocations and 18 frees (R's expected numbers). G07: 14 and 14.

**The first version was unsafe.** It accepted 4 of the 7 wrong programs in `adversarial/` (a span kept across the call, an element ref kept, two with an old length).
In the caller, the effect was passed on as a change of the elements (`data[]`), not as an exchange of the array. The second condition in `effect_apply` corrects that.
So these cases belong in the tests of any real change.

With the patch as it is here:

- `adversarial/`: 7 of 7 `bad_*` refused, 2 of 2 `ok_*` accepted, also with `NEWLANG_SUMMARY_ENTRIES=always`.
- `tools/diff.py`, seeds 1 and 2: 4,700 random changes; main, patch and patch with `always` gave the same verdict for each (632 accepted).
- 1,873 earlier inputs: none lost, 3 gained (the resource limit), 97 -> 41 s.
- 47 registered tests of summaries, recursion, heap arrays and proofs: 46 passed; `p2567_values` failed only because `gcc` was 13.3 here, and passes with GCC 14.

Not done: full CTest, an independent review, sums that hold arrays, extern C with exchanged arrays, OOM paths of the new branch.
