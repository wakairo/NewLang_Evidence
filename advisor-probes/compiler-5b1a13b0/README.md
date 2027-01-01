# Advisor probes at NewLang_Compiler main 5b1a13b0 (after the close of cycle 33)

2027-01-01 JST. Baseline: a674fc06. Release build, GCC 14, frontend only. Not reviewed by Track F, no ruling by Track M.
`own` = `ptr` + `Allocation` + `LifetimeDomain`, `heap` = `HeapArray`. Each result line: `program old(--check/--emit-c17-to) new(same) diagnostics`.

- **old-probes-rerun.txt** (238 sources): 17 newly accepted. 1 newly refused: `known-condition/own/e03_open_in_arm`, an exception that C has ruled. All 9 valid programs of `runtime-choice-then-use/own` pass (1 before).
- **Runs**: the 17, and `three_way` and `tournament`, with no failure and with the 1st to 5th allocation failing, ASan + UBSan: 114 runs, no report.
- **Early return, `ptr` only** (`choice-forms/own/early_return`, `early-return-and-reopen/own/er_*`): `if (p) { close b; return a; } else { unit }; close a; b` is refused with `P13-JOIN-PRECISION`, on both mains. `HeapArray` passes. The same function written as `if … else …` passes.
- **Newly refused with a run-time condition, `ptr` only** (`replace_in_arm`, `rp_rev`, `rp_nested_use`, `rp_param`): one arm closes the owner and opens a new one, the other keeps it, and the result is closed at once. a674fc06 accepts it, 5b1a13b0 gives `OWNER-SELECT-DEFERRED`. The closing report names constant conditions only.
- **Choosing by `match`** (`match_tag`, `match_tag_fn`, `match_option`, `fallback_if_vacant`) and **a function that takes the owner sum and a `ref`** (`extra_ref_*`): `ptr` refused, `HeapArray` accepted, on both mains.
- **merge-soundness** (#2670): 4 wrong programs accepted by a674fc06 are refused now; 6 others are refused by both; the 3 valid controls pass on both. `issue_BAD` and `match_BAD` are also accepted by the published tag `compiler-minus-0.7` (e3295614); the C made from `issue_BAD` reads out of bounds under ASan.
- **summary-of-pass**: for `fn pass(c: Cabinet) -> Cabinet { c }`, `--audit-summaries` prints `"variant":1` with `"holds":"always"` and no premise for `own`, though `probe(Cabinet::Vacant)` reaches it. The `heap` summary has no such relation. The `own` summary is not used today (`takes another owner or link`), and the wrong program is refused, so nothing unsafe is accepted. To be settled before `ptr` summaries are used.
