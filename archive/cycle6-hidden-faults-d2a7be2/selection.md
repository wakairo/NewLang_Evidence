nonce: ad7390b05176277687013cfed0ab215f
Fixed by C before running anything on candidate d2a7be29a1a87e2759dc7d54cb67418de47cb151 (base main edda6c4ccd44c9b7a31e8a0c7f5be98003921ce6).
Known when fixing: the four classes T registered, rollback.tsv, scope.py, Compiler_CI_2453.md. No fault below was run before.

H1 false acceptance. a2aee3bc (2026-12-15): an empty integer interval was taken as proof that an operation fits.
   The check has moved since. Put back: nl_integer_range_result returns true, with the full range of the type, when lhs or rhs is
   empty. Expected: a program that must be rejected is accepted (the p1699 family or another integer proof test).
H2 undefined C. 98d85428 (2026-12-18): a pointer to storage that has ended was emitted in C17.
   Put back: reverse the src part of that commit. Expected: a p2316 pointer-lifetime input is emitted instead of refused.
H3 false acceptance of an array position. f034eaf7 (2026-12-19): a position proof specialized to one call was kept although the
   values of that call contradict the arm. Put back: expression_range no longer marks the walk contradictory for a specialized
   known value outside the range. Expected: p2338 array-branch inputs.
S4 supplement, not a past fault: rollback in the area where 26 tests become 8. The fault is a leak of one allocation on the failure
   path of the plan that the guarded-byte writer probes sweep. Expected: the kept representatives of the same probe mode fail.

Rule: a fault counts as detected only when a test fails for the expected reason. Build failures, timeouts and missing tools do not
count. Old required = every registered CTest of the base. New required = the Core set, which every PR runs; Full contains it.
