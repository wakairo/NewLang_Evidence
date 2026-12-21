# P2412 compiler evidence

- [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2412)
- [P ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2412#issuecomment-7911035172)
- [P FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2412#issuecomment-7911143176)

Base `a892bbded8399ab0087a992fce49a988185fdc71` is the adopted Minus 0.7 tree. The candidate pin, complete 13-path diff and trial merge with #2411 are under `raw/`. The diff SHA-256 is `542ecab7cfeaba1c9b6c880d7caef8b92ab85e9c6b7e04541c35e50a0e16a697`. This candidate is built and qualified directly from the adopted base. The conflict-free merge tree with #2411 is a Git compatibility result.

`first-initial/` preserves the first measurement including the sum/Option direct assertions with nested calls, which stopped at ASSERT-CONDITION-PROFILE. `first/` freezes the same observations with the call results bound before each assertion. The direct siblings then pass CHECK, C17 and GCC O0/O2. The helper siblings for enum sum, Option and fixed Array stop at registration with P8-SIGNATURE-PRECISION. Compare their sources, raw stderr and remaining C17 in those directories. Each source set has a separate SHA256SUMS manifest.

`raw/trial-first.txt` records the first successful candidate stage comparison. `raw/native-final-gcc.log` and `raw/native-final-ubsan.log` record strict C17 O0/O2 on 12 positives and seven separate diagnostic, zero-stdout and no-clobber controls. The CTest probe uses the public CHECK/body/place views to observe the same real caller loan, result package and fixed-child Change. Live variant-payload loans block a whole-sum replacement through the helper. `raw/native-first-diagnostic.log` preserves a test expectation mismatch before correcting the definition-only negative to expect the observed type diagnostic.

The Release CTest focus includes 43 registrations from `raw/focus-tests.txt`, with two additional P2155 tests and a rerun of the final P2412 registrations. `trial/` retains the measured forwarding, ownership-dependency, layout and residual scope contrasts. Option carrying a Copy product and an Array of u16 reach native. Extracted borrowed-sum MATCH reaches the regular body but remains at SUM-BORROWED-MATCH-PROFILE. Whole-Array read stopped at LOCAL-READ-PROFILE on both pins. The returned Option/nominal sum cases use ordinary whole read and replace, and the fixed Array program uses its scoped elements.

Raw and source records are P-owned. The independent R inputs are separate.
