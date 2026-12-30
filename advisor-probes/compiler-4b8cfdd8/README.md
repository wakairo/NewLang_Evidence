# Advisor probes at NewLang_Compiler main 4b8cfdd8 (after cycle 28)

Evaluation of 2026-12-30 UTC. Baseline: main 0a4864c9. Release build, GCC 14.2, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F.

- **Unentered arm** (`unentered-arm*`, `tools/un.py`): 16 new shapes, each with a `HeapArray` and a `ptr` owner. With `ptr`, 13 ended in `P3-INTERNAL` before. Now 10 of them pass and run (ASan + UBSan, failed allocations, no leak) and 3 wrong ones are refused by an ordinary rule. `ok_swap_result` stays refused with `ptr` (choice of origin). `BAD_value_result_assert` has a syntax slip and is not counted.
- **Old inputs** (`tools/reg.py`): 3,167 files (compiler tests and the inputs with `match` on the previous probe branch): 0 lost, 3 gained, `P3-INTERNAL` 3 to 0. A smaller set than after cycle 27.
- **Held-out programs of cycle 27**: no verdict changed. With the ruling of Track M (`cycle28_m/PUBLIC-SCOPE.tsv` at 9b803743): `ptr` 4 of 8 in scope.
- **Audit pilot, candidate 04** (`v2568/audit28/owner-audit` at 801e6ddd, `audit28-variant04.txt`, `tools/v4.py`): `KEY.md` says that only the reply of SWAP is wrong and that both indexes store the correct swap. True for C. The Pank source also passes `left@tag` to the edit, so after the swap both keys hold tag 5 and tag 7 is lost. The two languages do not carry the same fault. `verify.py` counts 5 failures for both, because it stops at the first difference of a trial.

## Added for the recommendations after cycle 28

- `growable/`: which form of "read the new part when the growth succeeded" passes (`HeapArray`, `--check`). `orig` (= B4, a `bool` field beside the owner), `if_outside` and `inline_no_function` (no call at all): refused, `SPAN-ELEMENT-BOUNDS`. `sum` (the result is a sum with one variant per case) and `guard_len` (compare `len` first): pass, and run with failed allocations without a leak. `sum` needs the body of `grow`, `guard_len` passes with the summary. `BAD_sum` is wrong and refused. `A2inline` (a constant condition, no call): refused.
- `leak-reach/`: the old owner behind a reference given by the caller is dropped. Pank refuses `l2bad` and accepts `l2ok`. GCC 14.2 `-fanalyzer` warns when the caller is in the same file (`l2fix.c`), and is silent on the same function alone (`l2lib.c`). The caller of `l2lib.c` could hold the old pointer elsewhere, so silence there is not an error of GCC.
- Assurance prototype (`cycle28/c/assurance/assurance.py` at 71da48dc) on `v2568/audit28/owner-audit` `store.nl` (213 lines, 9 to 10 KB): baseline 4.2 s, 19.5 KB; with the change 4.7 s, 20.7 KB, 39 items, 26 of them marked as touched (22 by a callee, 4 by the body).
