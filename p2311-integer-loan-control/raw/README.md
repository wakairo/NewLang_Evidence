# NewLang #2311 · Pank Minus 0.8

Track P's compiler base is `6de0b3990f18d2e09b18b88e9333f69d96ee4186` and tree `e21c291f6c88ea4b63d8c1e91036c4c2e47c50eb`. The fixed candidate is `8fac7c233841a56224693917d31175d38ae95da9` and tree `59d8cb405d273613c1f50e0956d9043948f84839`. The 25-path full-index patch is 77,235 bytes, SHA-256 `2372007e086d7eeddc47192845c589398701f0303a01faf55e3dfe669bd4d4a2`. The individual GitHub receipts record the exact public pin and initial hosted CI state. [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7802520015) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7802665116)

## Fixed inputs

`originals/r2303` preserves the four programs, oracle, predictions, and disclosed raw results. `originals/r2308` preserves the five programs, original manifest, oracle, and disclosed receipts. The nine R programs are byte-identical in the regression fixtures. The independent R evidence has its own publication and authorship. [#2303 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) · [#2303 RAW](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797486003) · [#2308 archive](https://github.com/wakairo/NewLang_Evidence/tree/bdc963a66b35352ebd8ef3677f69a3fa14063104/r2308-20261217)

| Original | Unchanged base | Final qualification |
| --- | --- | --- |
| #2303-01 | CHECK 0, C17 4 | Genuine owned, C17 and strict native. Old operands (95,12), quotient 7, cell 0. Default check and true assume. |
| #2303-02 | CHECK 0, C17 4 | Genuine owned, C17 and strict native. Both observed values 0 and 236. Default check and true assume. |
| #2303-03 | `USIZE-DIVISION-ZERO` | Same operand and diagnostic, CHECK and C17 status 3, zero stdout and existing output preserved. |
| #2303-04 | Default check reaches the assertion trap | Same diagnostic and SIGABRT under strict native O0/O2 in default check. |
| #2308-r01 | First read loan rejected by `LOCAL-LOAN-PROFILE` | Genuine owned, C17 and strict native. Current value 7 is used outside the loan. |
| #2308-r02 | Subsequent read loan rejected by `LOCAL-LOAN-PROFILE` | Genuine owned, C17 and strict native. Store followed by current value 9. |
| #2308-r03 | Subsequent read loan rejected by `LOCAL-LOAN-PROFILE` | Genuine owned, C17 and strict native. Actual old value 4 and read value 9. |
| #2308-r04 | Read loan rejected by `LOCAL-LOAN-PROFILE` | `P3-TYPE-MISMATCH` on the read ref used as the write argument, CHECK and C17 status 3, zero stdout and existing output preserved. |
| #2308-r05 | Read loan rejected by `LOCAL-LOAN-PROFILE` | `P8-EXIT-DEPENDENCY` at the ending loan, CHECK and C17 status 3, zero stdout and existing output preserved. |

`baseline/results.json` records the first 2/9 outcome. The `final-oracles-*/results.json` and `standard-oracles-*/results.json` files record the final 9/9 with strict GCC and Clang O0/O2 under the two link configurations. The published conclusion uses the standard build. The owned observer checks the actual links and control edges. The separate wrong-observation input uses 8 in place of 7 and stays inside a bounded native timeout. The test capsule executes the false assertion only in check mode.

## Qualification records

- `normal-full-ctest*` preserves the original full run at `bf542e139a287fd499680e02e3f3e33a6f719df1`. It includes the Array4 shadowing diagnostic change, six older expectations at the changed boundary, and storage-related aborts. `compatibility-baseline` records the individual comparisons. `repair-targeted*` records the 13 targeted results after the fix and expectation reconciliation.
- `normal-intermediate-qualification` preserves the 1559/1560 run at `2f0eac91c53e245b7ed10051c667fc666414acba`. P596 found that the P589 historical runner had changed. The final test-only adjustment restores its original SHA-256 and applies the ending-scope oracle in the existing current adapter. `history-projection-targeted*` records the four passing P589/P596 integration, shared proof and parser OOM checks. The 44 original P596 manifest members match their frozen hashes.
- `normal-nopie-attempt` preserves the bounded apparatus run where a PIE observer could not link the non-PIE static libraries. The final full qualification uses the standard link settings. The final-fixed CTest inventories, terminal status, elapsed time, build logs and compiler digests are in `normal-qualification`, `address-qualification` and `undefined-qualification`. All three directories record the same Git head, tree and parent in `pin.txt`.
- `normal-reused-build-attempt` preserves the restarted CTest invocation that encountered an existing private `p1227-oom` output directory. P stopped that invocation, retained the previous test outputs in a separate local area, and ran a clean CTest output inventory with the same standard compiler and observer binaries.
- `address-oracles-on-pin.*` and `undefined-oracles-on-pin.*` record the separate exact-oracle runs using the same candidate's instrumented compiler, observer and strict generated C. Both runs completed successfully. The complete CTest runs provide the broader regression evidence.
- The concurrent sanitizer runs preserve the first full logs, including any test that stopped with `ENOSPC` during temporary output generation. Each affected test is qualified separately at the same head, tree and compiler digest. The recovery inventory contains the exact initial failures and the final qualification joins their verified results with the completed tests from the first run.
- `controls`, `controls-extra` and `adjacent-control` hold the separate sibling and denial measurements. The old frozen inputs and prior results retain their original bytes and identities. `final-self-review.md` identifies the implementation obligations checked by P.
- `compressed-members.tsv` records original size and SHA-256 for the raw members stored as deterministic gzip. `MANIFEST.tsv` records every archived member, including the compressed bytes. The independent restore verifies both levels.
