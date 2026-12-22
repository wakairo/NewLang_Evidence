# Baseline pairs on Compiler main 7cc4d3f

Track: Coordination. `pairs/`: `1-*` joins and exits (if/match), `2-*` direct/helper; `neg` must be rejected.
`borrowed-match-allocation/`: `v*` matches a value, `b*` the borrowed counterpart; the digit is the
number of successive allocations, 2 and 3 exceed the current limit. `r-main.txt` has the results.
Successful allocation path only. Compiler: Debug, frontend only; generated C as in run.sh.
