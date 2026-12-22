# C review of PR #2427 at 570b2876

Track: Coordination. main is 55c1074. `fuzz.py COMPILER TAG FROM TO` generates programs (branches as IF,
value MATCH, borrowed MATCH, three arms; Copy updates; raw or typed allocation; early Return),
enumerates all 48 inputs in a Python interpreter, and compares. A program with a leak, a use after
release or an out-of-range index on any input must be rejected. Native runs compare results on 5 of
the 48 inputs per program. Paths are absolute, under /tmp/ev/f.

Seeds 0-1499 on the candidate: 1,224 native with equal results, 162 illegal rejected, 113 legal
rejected, 1 stops in C17 (seed 567), 0 illegal accepted, 0 wrong results, 0 invalid C.
`cmp.py`, exit codes main -> candidate: 3->0 756, 0->0 468, 3->3 275, 3->4 1, regressions 0.
`san.py`: compiler built with ASan and UBSan, seeds 0-399, no report.
Allocation failure is not exercised by the generated programs.
`targeted/`: `bad-*` must be rejected. `variants/`: arms in which every nested arm returns.
