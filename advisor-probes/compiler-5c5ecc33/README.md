# Advisor probes at NewLang_Compiler main 5c5ecc33

Inputs for the 2026-12-25 evaluation of cycle 9 (PR #2497, #2500). Baseline: main 32df9c81.
Build: frontend-only Release, GCC 14.2.0. `generators/cmp.py DIR` checks each input with both
compilers (paths at its top) and runs newly generated C with -O2 and with ASan/UBSan. Columns:
input, baseline, new, native exit statuses, CHECK seconds of each. `sameC` means that the
generated C did not change, so it was not run again. CTest was not run, and allocation failure
was not injected.

- `results/previous-inputs-1225.txt`: inputs of the nine earlier directories (on the earlier
  `claude/project-thread-*` branches). Accepted 960 -> 981, none lost, no `_BAD` accepted.
- `carriers`: four facts (`bound`, `sum`: numeric limits; `room`, `count`: the relation
  `v = 8 - off`), each carried in 13 ways to its use. Limits survive all 13. The relation
  survives 4 (`let`, `fnargs`, `ifsame`, `afterif`).
- `range`, `forms`: checked sums, differences and loops in different source forms.
- `calls`: a function that frees everything it made, called 1 to 32 times, with results that
  depend on the choice inside it.
- `results/needs-ranking.txt`: recount of V's `v2496/estimate/needs2.tsv` (branch
  `claude/project-thread-lutf40`), by `generators/greedy.py`. No classification was changed.

`_ok` is valid and `_BAD` is invalid by the evaluator's reading of the spec. The generators
write two valid programs under a `_BAD` name (`sub_sub_BAD`, `recheck_BAD`). They are renamed
here. `loop_cursor` and `state` did not parse as v0 and are left out.
