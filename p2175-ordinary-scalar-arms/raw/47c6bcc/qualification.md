# P6 mixed-arm scalar replay

The fixed Trial 8 continuation authenticates pre-existing scalar operations in the ordinary source-issued IF and Return worlds. It checks the actual operand nodes in source order and retains the existing Change, owner, exit, and named-output contracts. Comparison uses the existing checked-kind/operator correspondence and truth rule. Unsigned arithmetic reuses the registered operation receipt and its source, binding, range, world and result validation. The existing C17 and H+T consumers retain their own admission conditions. [Fixed RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7515644044)

## Exact candidate

| Item | SHA |
| --- | --- |
| Protected Draft17.47 main | `6d0e2d7fbe4780fad1889c5fc38d2f9204467dea` |
| Main tree | `2429ee44a6e8306467a4a65039b2cd8bd18a2e90` |
| Previous Draft and sole parent | `50fe90e1ba5fb0d805049f4f1f53a616c8ac412b` |
| Previous tree | `5fefeddf8f1b42fa9804be9218a7e121bbd67513` |
| Candidate | `47c6bcca6602a079ff34966389b02ed26d16be14` |
| Candidate tree | `9f32ce8ea30337f862d0bc602683e08a8fcf31e0` |

The 8-path update diff has 18,196 bytes and full-index binary SHA-256 `73016e88c1bade06511a0dd0acba2ecb43717fae8d5496f34cd91d5877bc2e5b`. The 62-path main diff has 289,405 bytes and SHA-256 `e28fc69314643286f2e8ac573153d6a67af5820ee594ca294b04eedba095d587`.

## Original and current observations

| Genuine input | CLI CHECK on both pins | Original validator | Current validator |
| --- | --- | --- | --- |
| 893-byte paired original | 0, empty streams | 0, 0 | 0, 0 |
| 922-byte exact comparison | 0, empty streams | 3, 3 | 0, 0 |
| Combined scalar families through ordinary mixed exit | 0, empty streams | 3, 3 | 0, 0 |

The exact comparison SHA-256 is `44fc3f43deba6e14ad41308ffc38bd05ff78b6e06526700f0b956c8a82064d2c`. The combined fixture SHA-256 is `d6adaac5f51ce2b828d20373b279c39d5797bcd1edf2449ce353feed50a998ae`. Both genuine invocations in each source report one Change. The combined fixture exercises the opposite Return orientation, produces normal `usize(4)` and Return `usize(5)`, and checks actual destination and sibling facts. The borrowed normal fork reports Unknown for the quotient, remainder and comparison on the joined input. The other invocation reports Known values 5, 3 and false. [P first result](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7515784941)

Eleven accepted per-operation controls were rejected by the previous validator and validate now. They exercise five arithmetic operators, five comparisons and a bound comparison. The ordinary mixed writer's pre-existing parser rejects `!=` through its address-body syntax gate. The selected standalone `!=` and other comparisons pass the existing P2073 native test. Explicit numeric conversion receives its pre-existing callee diagnostic in this mixed source profile. The family audit also preserves the earlier refused chained operator, mixed type, overflow, underflow and zero divisor cases.

Ten output controls across the exact two pins match diagnostic bytes and emit no stdout. Existing named files retain their bytes, inode and timestamps, and an absent destination stays absent. The two new mixed forms still receive the prior pre-output C17 refusal. The exact historical P990 negative retains CHECK 3 and the original P6 diagnostic at 44:9–44:30. Earlier P990 positives pass. Initial setup with the unsupported `-o` option is recorded separately from the correct named-output command.

The complete frozen R input bytes, original outputs, head-qualified commands, and P-owned rerun logs are preserved in their separate prior or current cohorts. The R replay, eight byte-identical previous C17 outputs and 40 GCC/Clang strict C17 and native pairs at O0/O2 passed on the candidate. The original 1–16-field sweeps and registration limit also reproduced.

## Full qualification

- GCC Release with the pinned SDK and two T991 sidecars passed **1,480/1,480**.
- Clang UBSan passed **123/123**.
- Clang ASan/LSan initially passed 122/123 in the combined schedule. The existing all-Return rollback cohort timed out at 480.05s. It passed alone at 186.35s on the same binary and CTest settings. The initial JUnit, exact retry and reconciliation are retained under `address/`.
- The new scalar rollback cohort passed in 26.68s Release, 183.36s ASan/LSan and 62.80s UBSan with the effective 480s timeout. Prior standalone rollback sweeps passed in each mode.
- Whole-tree clang-format 23.1.3 and full-index diff validation passed.

Qualification recorded at `2026-12-08T12:12:43Z`.
