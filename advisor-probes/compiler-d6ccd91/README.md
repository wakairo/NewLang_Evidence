# Advisor probes at NewLang_Compiler main d6ccd91

Inputs for the evaluation of cycle 17 (PR #2579, #2580 and the small PRs after them), 2026-12-27 UTC. Baseline: main a534124.
Build: Release, Clang 18, frontend only. CTest was not run. Prototype = branch claude/project-thread-90ny58 at c92df85
(loops inside loops, search, arithmetic); reuse prototype = claude/project-thread-31rtar at 71ebd17. Paths in tools point to the work folder.

- Earlier inputs (1,727 `.nl`): accepted 1,250 -> 1,261. The one lost uses a name that is now reserved.
- `ordinary/`: 11 programs, about 500 lines, written before any compiler saw them (`as-written/`, SHA256). Four had mistakes of the writer
  (duplicate name, a span of structs in an export, `^`, m32 conversion and a field of a call result; words needed two more repairs);
  `fixed/` is what was measured. Accepted: a534124 3 (base64, ini, queue), d6ccd91 4 (and words), prototype 11.
  Refused at d6ccd91: P14-LOOP-NESTED 5 (bigadd, edit, rle, topo, utf8), PROOF-SEARCH-LIMIT 1 (sort), the product after a quotient 1 (varint,
  not required by the specification of that main). `tools/func.py`: the C of the prototype agrees with Python references in all runs.
  The writer knows the language, so this is not an independent measurement.
- Random changes (`tools/fuzz.py`), C run 1,500 times each under ASan/UBSan/LSan with allocation failures: d6ccd91 386 accepted programs,
  prototype 313 accepted programs, no memory error or undefined behaviour in either; 18 in each did not end. With every linear proof
  question answered with yes, the same tool finds 8 of 136 and 21 of 140.
- Size (`tools/size.py`): two parsers, 765 lines: P2-NODE-LIMIT -> accepted, 4.7 s, 393 MB (reuse prototype 1.5 s, 205 MB).
  `fanout3_level5.nl` (9 lines, five levels of three calls) is refused with P3-RESOURCE-LIMIT by a534124, d6ccd91 and both prototypes.
  Track T's `again/sheet.nl` (693 lines): the prototype stops with P13-BRANCH-WORK-LIMIT after 26 s.
