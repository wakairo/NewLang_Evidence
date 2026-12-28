# Advisor probes at NewLang_Compiler main 64ecc574

Inputs for the evaluation of cycle 19 (PR #2592, #2594), 2026-12-28 UTC. Baseline: main 73012644. Build: Release, Clang 18, frontend only.
CTest was not run. `cand` = 138c6f5c (PR #2593, not merged). `patch` = 138c6f5c with `read-only-owner-ref.patch`.

- Earlier inputs (1,772 different `.nl`): accepted 1,325 -> 1,327, none lost (`results/reg.txt`). `cand` 1,345, none lost against main
  (`results/regc.txt`). Two of its 18 new ones are named BAD (bsearch_BAD, readline_scan_BAD0); I read both and they are safe programs.
- Track R's 40 new originals (archive/cycle19-r-originals 829ee63b): 28 -> 34, `cand` 36, `patch` 37. Large ones 1, 1, 3, 4 of 6.
  For main and `patch`, R's own `measure.py` also ran what is accepted (GCC 14.2, Clang 18, ASan/UBSan, values, releases): 34 and 37 pass.
  No wrong program of the 40 is accepted. The 40 of cycle 18: 25 -> 32, `cand` 37.
- `fanout3_level5.nl`, unchanged: refused -> accepted in 0.9 s, 576 MB.
- `read-only-owner-ref.patch`: lets a recursive call pass `ref<read, S>` where S owns heap arrays, if no parameter that the function may
  write has a type that lies in S (or S in it). The signature alone says that nothing in S changes, so no list of written fields is needed.
  It accepts L04 and changes nothing else in 1,932 inputs. L02 still needs a `ref<write, S>`. An experiment, NOT reviewed, and tried on originals
  that were already public, so 37 is not an independent result. `rewrite/L04r.nl` is L04 with spans in place of the ref; `cand` accepts it too.
- `recursion-attacks/`: five small programs that would be safe only if a recursive call changed nothing. All are refused by all versions
  (tree_alias is in fact safe; it is refused because the types overlap).
- Random changes (`tools/fuzz.py`, about 85 s each, C run 1,500 times under ASan/UBSan/LSan): main 302 accepted, `patch` 310 accepted,
  no memory error or undefined behaviour. 25 and 28 of them did not end within 3 s.
