# C review probes for PR #2426 at b51a71e3

Track: Coordination. Each program in four forms: `val` value match, `bor` borrowed match, `if`, `dir` no branch.
aNbM: N allocations in the arm, M after it. `nest`: one inside another. `leak` must be rejected.
`r-main.txt` is main 7cc4d3f. `r-inject.txt`: allocation failures by attempt, ASan and UBSan build.
