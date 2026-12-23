# C review of PR #2452 (HEAD 9cb2f3aed47be010cdb06cc2a7a1472f1aa0bb37, tree 22527e015fd64b558654f27cc608e9939bc575d1)

GCC 14.2.0. The compiler was built with NEWLANG_FRONTEND_ONLY=ON.

- baseline-positive.txt, baseline-negative.txt: the generators of ../cycle5-baseline-6eb4553 on this HEAD. 57 of 65 positives
  reach native (17 on main). The other 8 loop over a literal `usize(0)` (#2435). Every negative reaches its intended check.
- adversarial/mk.py: 26 negatives (outer resource freed in a loop, leaks on return, break and continue, swapped roots, freed
  siblings) are all rejected. Two safe forms are also rejected: `ptr-out-of-arm-copy`, and `outer-freed-on-break`
  (P6-JOIN-PRECISION), where the arm that breaks frees a resource made before the loop.
- adversarial/mk2.py: 15 programs that try to carry a `ptr` out of its arm or iteration are all rejected, mostly before the
  stale-node check. They are not evidence for that check. Four safe forms with the same shape are rejected too.
- random/af.py: random programs that allocate anywhere, compared with an independent evaluator of my own.
  `python3 af.py COMPILER 0 1200`: 717 native with the same value, requests and release order on 44,094 paths (every n-th failure
  and every failure from the n-th); 277 illegal programs all rejected; 147 without an allocation were not run; 59 programs have no
  illegal path in the inputs that were tried but are rejected. All 59 come from odd seeds, which plant one broken responsibility.
  No wrong value, wrong release or unsound acceptance.
- The compiler built with AddressSanitizer: no report on 784 inputs (500 random, the rest from the lists above).
- ../cycle5-review-a60ed08 array fuzzer again: 800 programs, no wrong value, 400 illegal all rejected.
- CHECK to C, seconds: 32 allocations in a row 0.05, 24 nested 0.09, 32 in a loop body 0.08. 64 in a row stop at the existing
  limit P3-RESOURCE-LIMIT.
