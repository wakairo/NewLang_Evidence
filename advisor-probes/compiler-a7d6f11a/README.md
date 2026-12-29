# Advisor probes at NewLang_Compiler main a7d6f11a (cycle 23, closed)

Inputs for the evaluation of 2026-12-29 UTC. Baseline: main ec0fd296. Build: Release, Clang 18, frontend only, 4-core container. `newlangc --check` unless noted.

## main ec0fd296 -> a7d6f11a

- 7,590 earlier inputs (all `.nl`/`.pank` of the advisor branches, R's originals, cycle 23): 0 lost, 10 gained. Track R's 40 of cycle 21: 19 -> 20 of 20 right ones, 0 of 20 wrong ones, 24 -> 11 s. `results/main-old-new.txt`
- `tools/fz_exchange.py`: random changes of the exchange and owner-continue cases. 12,840 with the verdicts only: nothing accepted before is refused. 2,460 more with the generated C run under GCC 14 ASan + UBSan: 378 accepted, no sanitizer report.
- `shapes/own_*`, `real_owner_rebuild`: the rebuilt owner in `continue`. Accepted: the published form, also in a function. Refused: with a second loop parameter, inside another loop (the text then speaks of "a different or unsupported owner", which it is not), with a ptr + Allocation + LifetimeDomain, through a helper that rebuilds in an `if` (`P13-JOIN-PRECISION`). The `heap_*` ones are Deferred in the spec (3.2c, loop parameter).
- `shapes/hint_*`: the new bound is shown only for an unsigned `name op literal`. Not for two names, a field, a `read(...)`, a call, or signed types. Of 80 arithmetic refusals in R's originals, 9 have it.

## How much is decided without the bodies

`patches/measure-without-bodies.patch` (a measurement only) tries each definition with nothing but signatures and summaries, and prints whether that is enough. `tools/rel.py` runs it over R's originals of cycles 11-14, 18, 20, 21: 550 programs, 421 accepted by main.

| | main | with the patch below |
| --- | --- | --- |
| programs that need no body of a callee | 331 of 421 (79%) | 398 of 421 (95%) |
| of them the 20 right ones of cycle 21 (large) | 0 of 20 | 15 of 20 |
| definitions with calls that need a body | 161 of 1,649 | 46 of 1,649 |

137 of the 161 stop first at a callee without a summary. The usual reason in the audit is "returns a heap array": a sum such as `Option<HeapArray<u8>>` or `Option<Owner>`.
It tells of the check of definitions in one source, not of a real separate compilation. S30's seven definitions all pass without bodies.

## A summary for functions that return an owner in a sum (`patches/summary-returns-owner-in-sum.patch`)

An experiment, not a candidate for main: a result can be a sum whose payloads are what a result can already be (plain data, heap arrays of it, structs of these).

- 7,590 inputs: same verdicts and first diagnostics as main. The time does not change (104 s).
- `tools/fz_sum.py`: 8,520 random changes of right programs that return such sums: same verdict as main for each. Accepted ones with a `main` ran under ASan + UBSan: only refusals of huge allocations by the tool.
- `sum-hand/`: 6 wrong ones refused, 3 right ones accepted.

- The registered CTest (GCC 14, frontend only, 1,474 tests): 1,472 passed. `p1544_native` and `p694_named_output` fail here on main as well (no Clang sanitizer runtime in this container for the first).

Not done: the LLVM build and Clang 23, an independent review, OOM paths, functions of C.

## Why S30 passes now (`tools/trace_tries.py` prints each try of a definition and its proof work)

Only `rejoin` differs. The narrow search refuses it in both versions (`USIZE-ADDITION-PRECISION`). The wide search by the summaries decides it:

| compiler | work of that search | verdict |
| --- | --- | --- |
| ec0fd296 | stopped at the limit of one try (`TOLD_WORK`, 1,000,000) | refused |
| ec0fd296, limit raised to 200,000,000 | 3,323,018 | accepted |
| a7d6f11a | 24,761 | accepted |

So the prover did not learn a new relation: the summary of `append` (it replaces an array through `reserve`) makes the same search about 130 times smaller. It still passes by the wide search only.

## Owners in loops, against the spec

`keep2`, `real_owner_keep`, `nested_keep` (an owner handed on unchanged) are accepted. Refused: `swap2` (two owners change places), and the rebuilt ones above.
Spec 27.5 allows a transformed carry and 27.6 several arguments; it lets a compiler refuse where the identity is lost. The same section says that nested-loop production is Deferred, so `own_in_outer_loop` is outside the lower bound.
