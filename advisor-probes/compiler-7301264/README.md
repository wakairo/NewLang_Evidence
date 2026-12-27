# Advisor probes at NewLang_Compiler main 7301264

Inputs for the evaluation of cycle 18 (PR #2588, which holds #2587), 2026-12-27 UTC. Baseline: main d6ccd91.
Build: Release, Clang 18, frontend only. CTest was not run. `rec` = the recursion candidate 395c1545 (not merged, based on 5c4acd41).
`cap` = main with `span-length-bound.patch`. Paths in tools point to the work folder.

- Earlier inputs (1,753 `.nl`): accepted 1,270 -> 1,329, none lost (`results/regression.txt`).
- Track R's 40 originals (archive commit 8465a196), run again: d6ccd91 6, 7301264 25, `rec` 32 (large ones L03, L04, L05). The 40 wrong
  programs are refused by all three. Six of the seven that only `rec` accepts have a main and end without a report of ASan/UBSan;
  L03 has no main and was only checked. L01 and S32 stay refused in `rec` because an owner is in, or behind, a parameter.
- Size: `fanout3_level5.nl` of compiler-d6ccd91 (9 lines) is STILL refused with P3-RESOURCE-LIMIT. `results/fan.txt` shows when: a cursor that
  starts at a known number. With `pos: usize(0)` 243 calls of `put` are refused; with `pos: a` (a parameter) 3^12 calls are accepted.
  Reading only, or a store of a constant, is accepted. My reading, not traced in the compiler: the range of the cursor grows by one
  with each call, so no earlier answer has the same or weaker conditions. 300 calls in a row in one function are refused too, 200 are not.
  Renamed copies of one program without calls between them grow in proportion: 1,200-1,300 lines, 0.9-1.3 s, 23-26 MB.
- `ordinary/`: ten programs written before any compiler saw them (`as-written/`, SHA256). Four had mistakes of the writer (csv, histogram,
  matmul, ring); `fixed/` is what was measured. Accepted: d6ccd91 0, 7301264 4 (compact, growvec, histogram, report), `cap` 6 (and csv, ring).
  The four agree with Python references in 3,000 runs each. Refused: a relation of loop values (bsearch, merge), an index `y * w + x`
  (life, matmul). The writer knows the language, so this is not an independent measurement.
- The length of a span: a count that starts at 1 is refused and one that starts at 0 is accepted (`pairs/count_start1.nl`,
  `count_plain.nl`), because a span of 2^64-1 elements would make it overflow. The specification already excludes such a span: the section on HeapArray
  (allocation) and the checks at the C boundary (31.1) both stop at PTRDIFF_MAX. The patch tells the checker so in four places. It is an
  experiment, not reviewed. It accepts csv, ring, count_start1 and two earlier inputs (memmem, strstr), loses none of the 1,753,
  removes the first of the two reasons of L06, and does not change the count of 25 of the 40.
- Random changes (`tools/fuzz.py`), C run 1,500 times each under ASan/UBSan/LSan with allocation failures: 445 accepted programs, no memory
  error or undefined behaviour, 24 of them did not end. With linear proof questions answered with yes, the same tool finds 14 of 115.
