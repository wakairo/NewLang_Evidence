# P2410 compiler evidence

- C release https://github.com/wakairo/NewLang_Compiler/issues/2410
- P ACTUAL https://github.com/wakairo/NewLang_Compiler/issues/2410#issuecomment-7910135887
- P FIRST https://github.com/wakairo/NewLang_Compiler/issues/2410#issuecomment-7910223946

`raw/candidate-pin.txt` contains candidate HEAD, tree, and parent in that order. The full-index binary diff SHA-256 is `162d2b8e026807002ab1eb92419ec27c41dca33411144946482b37acabe27e13`.

`first/` keeps the unmodified seven source inputs and their original CHECK and C17 outputs. Verify its own `SHA256SUMS` from inside that directory. `raw/base-results.tsv` records the baseline stage and diagnostics. P's four formerly precision-limited inputs were reused byte for byte in the committed tests. The prior two-arm control already passed.

The 34-test Release run and first failure logs are retained. Four integration tests initially lacked their dedicated executables. `raw/focused-replay.log` records all four passing after rebuilding the probes. `raw/old-boundaries.log` adds six distinct tests for legacy arithmetic/ended-root behavior and the live Array/sum-loan runners. The final candidate tests rerun the three P2410 registrations. `raw/native-final-gcc.log` and `raw/native-final-ubsan.log` record GCC and Clang/UBSan strict C17 O0/O2 on 11 positives and three diagnostic/no-clobber controls. UBSan applies to the generated programs. The first owned test over-specified an abstract fact from an older nested IF. Its replacement compares the sealed arm's actual facts, including Unknown, and the native oracle still checks exact values. The temporary-directory error was in the no-clobber harness and its first output is also retained.

`adjacent/` contains P-owned exploratory controls. Single Option result cases reach native. Sequential Option results interleaved with a change-bearing caller stopped at CHECK's closed-frame check, with unchanged controls measured separately. The direct sum, Option and fixed Array read cases reach native. Ordinary named helper extraction stops at signature registration with `P8-SIGNATURE-PRECISION`. The copied one-resource responsibility control comes from previous public P evidence. C's report of its independent R result is linked below. [C responsibility receipt](https://github.com/wakairo/NewLang_Compiler/issues/2410#issuecomment-7910289278)
