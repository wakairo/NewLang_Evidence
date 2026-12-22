# #2422 Track P: one rule for joins and exits

Probes, tools and first results for [NewLang_Compiler #2422](https://github.com/wakairo/NewLang_Compiler/issues/2422), part 1.
Base: `55c1074943d9f1d0eff85d987b49a900342f0fe4`; the `main` columns were measured on `7cc4d3f2156668a320f11f762e6dfc30f62ef6c6`, before #2421.
`join/coordination-pairs` copies the examples that Coordination published on GitHub. Everything else is P's own input. No independent R input or oracle was read.

| Path | Content |
| --- | --- |
| `join/pairs` | One program written as IF, value MATCH and borrowed MATCH, two and three arms (`genj.py`). `neg-*` leave an obligation |
| `join/allocation` | The choice is an allocation: one arm changes an outer place, returns, or releases another grant |
| `join/soundness` | A value after a join or exit must not be known more precisely than every edge allows |
| `results/*-main.txt`, `*-candidate.txt` | CHECK, C17 and native exit codes for O0, O2 and ASan+UBSan |
| `results/rewrite-if-to-match*.txt` | Mechanical IF to MATCH rewrite of accepted repository tests, on main and the candidate |
| `results/rewrite-inside-loan-*.txt` | The 99 unmet branches and the 165 recursive-node programs of #2394, measured again |
| `results/ctest.txt` | Full CTest and the regressions it found |
| `tools` | Generators, runner and rewrites. Paths are those of the original container |
