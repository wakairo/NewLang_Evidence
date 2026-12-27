# Advisor probes at NewLang_Compiler main a534124

Inputs for the evaluation of cycle 16 (PR #2562), 2026-12-27 UTC. Baseline: main 56c8f06.
Build: Release, GCC 14, frontend only. CTest was not run. Paths in the generators point to the work folder.

- Earlier inputs (1,721 `.nl` of the sixteen earlier directories): accepted 1,179 -> 1,181. Three new ones are right (they write and
  then return a sum). The one lost is Track F's `limit_flip_from_F.nl`, which must be refused. No generated C changed.
- `generators/fz2.py`: random changes of three new programs (`inputs/base_*.nl`: a header table in a heap array of structs, element
  fields through functions, a cursor that writes and then returns). All three were refused at 56c8f06 and are accepted now.
  2,800 changed programs, 630 accepted and run 3,000 times each under ASan/UBSan/LSan with allocation failures, 3 did not end,
  0 memory errors. Power: when every linear proof question is answered with yes, 31 of 187 that run to an end are found unsafe.
  Two weaker breaks (one element-bound comparison, one subspan check) were not noticed.
- Size limits, the same at 56c8f06:
  - `NL_PARSER_MAX_NODES` is 4096 for one source. Nodes used: jsmn `spans.nl` 2,074; picohttpparser `p2.nl` 2,881, after the eight
    later changes 3,216 (433 lines). `inputs/two_parsers_765_lines.nl` (p2 and a renamed copy) stops with P2-NODE-LIMIT.
    With only that constant raised to 65,536, `--check` accepts it in 10.5 s (p2 alone: 4.3 s).
  - `NL_SEMANTIC_MAX_ENTRIES` is 4096 for one entry with all of its calls, and each call checks the body again.
    `results/call-tree.txt`: a writer whose levels call the one below three times is refused at five levels (9 lines).
