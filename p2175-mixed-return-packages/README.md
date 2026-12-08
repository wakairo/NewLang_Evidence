# P6 mixed IF and Return qualification

Trial 8 uses the fixed Draft17.47 CHECK contract. The two independently typed packages are the sole normal IF result and the explicit Return to the registered enclosing function. This repair authenticates each against its source edge, checked type, live or ended world, and actual Changes and preserves the separate legacy C17 and H+T admission rules. [Fixed contract](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7504242459) · [Continuation](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7513721903) · [Second contrast](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7513739140)

## Pins

| Item | SHA |
| --- | --- |
| Protected main | `6d0e2d7fbe4780fad1889c5fc38d2f9204467dea` |
| Main tree | `2429ee44a6e8306467a4a65039b2cd8bd18a2e90` |
| Previous Draft and sole parent | `c6c112c5c621bd755428e919b14dc98b1e5ff440` |
| Previous tree | `69d6910372a1636dd0d64da091005df8b16194c9` |
| Qualified candidate | `50fe90e1ba5fb0d805049f4f1f53a616c8ac412b` |
| Candidate tree | `5fefeddf8f1b42fa9804be9218a7e121bbd67513` |

The full-index binary update diff has 9 paths and 32,075 bytes with SHA-256 `25ccdb8c767842e41f1a67216712feb33a555e6ae34d92f7ae12cc12107eb2b2`. The base diff has 58 paths and 276,949 bytes with SHA-256 `08d907136640d79701d0c8c3fefd2e510f855b51a4c3f7c0fa94c691429571b5`. Both original diff byte streams are in this cohort.

## Original and final observations

| Frozen source | Bytes | CHECK on c6c112c | CHECK on 50fe90e | C17 on 50fe90e |
| --- | ---: | --- | --- | --- |
| mixed-unit | 893 | 3, P13-JOIN-PRECISION 20:9–20:39 | 0 | 4, stdout 0 |
| mixed-distinct-types | 1937 | 3, P13-JOIN-PRECISION 33:9–33:31 | 0 | 4, stdout 0 |
| all-return-unit control | 901 | 0 | 0 | 4, stdout 0 as before |
| mixed-three-fields control | 1908 | 0 | 0 | 4, stdout 0 as before |
| exact P990 H+T | 3988 | 3, P6-JOIN-PRECISION 44:9–44:30 | 3, same span and diagnostic | 3, stdout 0 |

Both mixed source hashes match C's announced witnesses and the committed fixture bytes. P's original diagnostics use their recorded relative filenames, so their stderr byte streams have their own hashes. `raw/first` contains the original inputs' argv, status, stdout, stderr, byte counts, SHA-256 strings, and named-output snapshots. `raw/iteration-one` and `raw/iteration-two` contain the first locally repaired measurements and the focused Debug regression. The final compiler path and hashes are in `raw/50fe90e`. [P ACTUAL and first result](https://github.com/wakairo/NewLang_Compiler/issues/2175#issuecomment-7514712629)

The positive owned tests verify both Return orientations, independent unit and scalar packages, a normal edge with no Change, a Return edge with no Change, actual field and displaced values, and unchanged sibling facts. The negative owned tests reject a mismatched ended world, substituted result package, and event borrowed from the opposite arm. The integration test asserts exit 4 on the new C17 forms, with no stdout and unchanged named-output bytes and inode. The existing exact P990 negative and former H+T and ordinary positives were measured. New operations reuse the existing registered formal and field proof, and frozen gate sources, public interfaces, specification and CI configuration are retained.

The arity witnesses preserve the two original inputs at three fields. CHECK accepts the all-Return sweep and both mixed sweeps for field counts 1 through 16. Count 17 reaches the prior compiler-wide P3-RESOURCE-LIMIT. Their generated input bytes, argv and original outputs are archived.

## Qualification

- GCC Release with the pinned SDK and both T991 sidecars passed **1,479/1,479**.
- Clang ASan/LSan and UBSan each passed **122/122** on the exact candidate. The measured inventory includes the indirect `p990_oom` prerequisite.
- The frozen R gate, two extra retained rollback sweeps per mode, and ordinary positive, refused, output-preservation and state validation checks passed. The P605 and P634 historical tests passed.
- The eight older generated C results are byte-identical. The GCC/Clang O0/O2 matrix passed **40/40** strict C17 compile and native execution pairs.
- Whole-tree clang-format 23.1.3 and full-index diff validation passed.

The new grouped rollback test has an effective 480-second CTest deadline. Measured local durations were 36.32 seconds, 228.60 seconds, 106.16 seconds in Release, ASan/LSan, and UBSan respectively.

Qualification recorded at `2026-12-08T11:23:31Z`.
