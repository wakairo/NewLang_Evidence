# Track R2178 confirmation on 24c2eaff

The frozen suite was run once under the confirmation release, on
2026-12-11 from 11:00:26 to 11:00:50 JST. The same isolated R-only Cloud,
toolchain and observation apparatus were used. Candidate and baseline were
built separately in new Release build directories. GCC 14.2.0, Clang
19.1.7, CMake 3.31.6, Ninja 1.12.1 and LLVM SDK 23.1.3 were recorded.

| Target | HEAD | Tree | newlangc SHA-256 |
| --- | --- | --- | --- |
| Candidate | `24c2eaffc79880296379b837ba91b74caa89b63e` | `35649057ba4daa59128beb957ea9e75c7132148e` | `18e7e11d8d9b78bfba80e437b63f4d34efb26cc25a8595cd2b76f16790089937` |
| Baseline | `ec18dc28ae091e325b02a24bcb035508ba17b39f` | `3870b6f158e6326a4b264b6a207266134029bb7a` | `39602b7992645f678c206db30a1e64006dc613a52ab732cc96f1ce4b83222c18` |

The candidate's parent was `2668190e9f64c0dc0c68d5b743839bb6d2e6e665`.
All five suite blobs matched the frozen `51daafb81026f24459ba789dda5f5d1d6880ca7c`
before and after the run. The frozen runner was executed from the R checkout.
The mapping was rederived from this candidate's ordinary emitted C using
the same AST-based procedure. The procedure was sealed before values were
observed. The independently derived mapping has the same bytes as FIRST.
All 53 emissions reproduced byte-for-byte between mapping and suite stages.

- Mapping SHA-256 `f921b95364133be2252059a7fc1d06b226af2bfb1f2e789057cc6f843aeaddc9`
- Derivation SHA-256 `30f7afd733236fcd30269653f4d154f05a70402c0798089d5c312411ad6c2a0a`
- Raw results SHA-256 `9bedd33401594a9f33cd50bf35197de75250910928dce55ecfae64d6c7293f6a`

**PASS for the layers in the Coordination confirmation criteria.**
N01–N46 and M01–M07 passed CHECK, C17 emission, GCC and Clang strict C17,
native runs, and value/state/exit checks, with 156 observations per
compiler. OLD passed the ordinary native controls. X1 and X2 passed.
The three base-native rows N01, N11 and OLD had byte-equal C. The other 51
rows were BASELINE_NOT_NATIVE. Byte differences are recorded as
observations under the release criteria.

The frozen runner returned **1** with no STOP. The project-specific X3,
X6 and X7 failpoints remained NOT_TESTED. The built-in supplementary
allocation wrapper registered PARTIAL (512 of 1,628, 512 verified
rejections with rollback and retry) and PASS_WRAPPED_ALLOCATIONS_ONLY
for fragment (353 of 353). No unsafe acceptance was observed. No producer
implementation, tests or PR body entered the review.

The separately retained original FIRST was re-fetched from its fixed
Evidence commit and all 5,405 original members were compared again.
The confirmation's raw payload contains 5,404 files and 67,945,679 bytes.
The archive and manifests retain the original outputs.

[Coordination release](https://github.com/wakairo/NewLang_Compiler/issues/2178#issuecomment-7607079870) · [Original FIRST evidence](https://github.com/wakairo/NewLang_Evidence/tree/8c3dafade052284e02b6cdfb70bd2aa815631228/r2178-first-2668190e)
