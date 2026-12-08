# P2175 scalar replay in ordinary normal and mixed IF edges

The same Draft #2176 continues under Draft17.47 and the fixed Trial 8 CHECK contract. [C release](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7517857738) · [C clarification](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7517914014) · [P FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7517973096) · [P audit checkpoint](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7518468584)

## First exact measurement

The published predecessor was `51441b5f079e03ca416241c0f9b9ad171695419b` and the base was `6d0e2d7fbe4780fad1889c5fc38d2f9204467dea`. Frozen R `unilateral.nl` is 647 bytes and has SHA-256 `2a9df36a84c39b35a08ff83abd1acc11d74b32e7a2bfb5ab3d75ca523effa4db`. The exact then-arm comparison contrast is 676 bytes and has SHA-256 `893ac4a2b624c95f64c2b65366340acac6e1975799072dd4ef65fb3ca29a2662`. Both CLI CHECK runs gave 0 with empty streams. At the actual true and false calls the genuine field and Change getters succeeded. Both validators gave `0,0` for the original and `3,3` for the contrast. The frozen R observer passed the original and stopped at its exact validator assertion on the contrast.

Both normal edge results are 16. The then arm closes one loan and records the same field Change, 16 to 67. The else arm reads 16 in its own world and records no Change. The sibling stays 91 in both worlds. First input bytes, hashes, commands, diagnostics and unmodified outputs are under `first/` and `raw/first/`. The first P observer's mistaken event-count assertion is preserved along with the paired rerun on that exact predecessor. The read-only arm has one read event. The original qualified binary is retained at its measured hash.

## Repair scope and audit

Both normal and Return-bearing ordinary field proofs use the existing operation replay for actual operands, their order, the comparison truth or arithmetic receipt, and their own state. A local Change uses the issued lexical loan. Existing Return and formal validation continues to establish each edge's custody and cleanup. The same layout check excludes historical no-layout H+T proofs. The C17 field-IF preflight retains the old operation boundary and shares the CHECK walker's operation classifier.

The unpublished scalar-only preview restored the field and Change validators. It also exposed a C17 problem on near neighbors of the existing p713 field IF. Comparison and add were admitted, and the remainder forms exited 1 after writing 1,002 and 1,003 bytes. Those first streams and the preview patch are retained. The final profile refuses these extensions before output and preserves the legacy C17 bytes. Ordinary local mixed exits of the adopted P2095 shape also used this same replay. Both the normal-arm and Return-arm scalar contrasts, including the reversed orientation, change validator 3 to 0. The original P2095 C remains byte-identical. The earlier private checkpoint `f4525259e594668ef1008b19454b86116fc94290` and unfinished local outputs are preserved separately from final results.

The 69-row two-normal audit covers the Change arm, the read-only arm and inside the loan. Each position has 11 repaired validator pairs and 12 unchanged frontend refusals. The local mixed-exit audit covers both the normal and Return arms. Each position has 12 repaired scalar receipts and 11 unchanged refusals, including the exact source-supported `!=` case. The paired stdout and named-output audit includes existing byte/inode/time state and absent destinations. Normal three-field and local typed mixed profiles retain the same measured proof entry points. The frozen no-change control retains its prior CHECK behavior. Previously measured mixed and all-Return witnesses match their validation receipts on the final pin.

The exact P990 negative stays CHECK 3 with `P6-JOIN-PRECISION` at 44:9–44:30 and byte-identical diagnostic. Both P990 positive controls pass. The frozen R observer and oracle were obtained at the exact disclosed R commit. The active copies of the R fixtures and all other files under its directory are unchanged from the trial's public predecessor.

## Exact pin

Final HEAD `cdb458e70a6ceb41c99a9aa06520246df4a3fca5`, tree `3870b6f158e6326a4b264b6a207266134029bb7a`, sole parent `f4525259e594668ef1008b19454b86116fc94290`. The two repair commits are forward history on `51441b5f079e03ca416241c0f9b9ad171695419b`.

- Two-commit update diff 9 paths, 19,839 bytes, binary full-index SHA-256 `74a679863fa0a13e29f49ee6649970b5a2b3398081c8388db5c8d92949f93c0e`.
- Protected-base diff 67 paths, 306,179 bytes, binary full-index SHA-256 `a9581dc9e340b809b1254a531cda17408e4a7e469fdd0b5fb9a63ae8679c2f77`.
- Final commit diff 8,232 bytes, binary full-index SHA-256 `0673f7a99bd63ff5b779736099c0a5f58c1ccd6b6cde30a919ed6dba9e8af7b5`.

## Complete local qualification

The CMake dependency and CTest selection audit records 9 paths, 95 direct build targets, 351 transitive build targets, 1463 CTests with affected executable arguments, all 1483 normal and 126 selected sanitizer CTests

- Release with both T991 sidecars passed 1,483/1,483. Total Test time (real) = 962.10 sec
- ASan/LSan passed 126/126. Total Test time (real) = 1191.67 sec
- UBSan passed 126/126. Total Test time (real) = 520.29 sec
- The new two-normal and mixed local rollback groups, prior rollback, P605/P634 history, P990, frozen R, output preservation and pinned formatting passed on the registered selections.
- Twenty inputs were compared for exit, stdout, diagnostic and named output preservation under both pins. Fifteen historical generated C outputs stayed byte-identical. Forty strict GCC/Clang O0/O2 C17/native pairs passed.
- The two supplemental prior-source allocation sweeps passed in Release, ASan/LSan and UBSan.

Local sanitizer selection is the 126 names in `sanitizer-tests.txt`. The whole normal registry covers the remaining tests. Hosted CI is recorded separately.
