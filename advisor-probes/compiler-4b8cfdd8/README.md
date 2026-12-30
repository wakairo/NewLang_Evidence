# Advisor probes at NewLang_Compiler main 4b8cfdd8 (after cycle 28)

Evaluation of 2026-12-30 UTC. Baseline: main 0a4864c9. Release build, GCC 14.2, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F.

- **Unentered arm** (`unentered-arm*`, `tools/un.py`): 16 new shapes, each with a `HeapArray` and a `ptr` owner. With `ptr`, 13 ended in `P3-INTERNAL` before. Now 10 of them pass and run (ASan + UBSan, failed allocations, no leak) and 3 wrong ones are refused by an ordinary rule. `ok_swap_result` stays refused with `ptr` (choice of origin). `BAD_value_result_assert` has a syntax slip and is not counted.
- **Old inputs** (`tools/reg.py`): 3,167 files (compiler tests and the inputs with `match` on the previous probe branch): 0 lost, 3 gained, `P3-INTERNAL` 3 to 0. A smaller set than after cycle 27.
- **Held-out programs of cycle 27**: no verdict changed. With the ruling of Track M (`cycle28_m/PUBLIC-SCOPE.tsv` at 9b803743): `ptr` 4 of 8 in scope.
- **Audit pilot, candidate 04** (`v2568/audit28/owner-audit` at 801e6ddd, `audit28-variant04.txt`, `tools/v4.py`): `KEY.md` says that only the reply of SWAP is wrong and that both indexes store the correct swap. True for C. The Pank source also passes `left@tag` to the edit, so after the swap both keys hold tag 5 and tag 7 is lost. The two languages do not carry the same fault. `verify.py` counts 5 failures for both, because it stops at the first difference of a trial.
