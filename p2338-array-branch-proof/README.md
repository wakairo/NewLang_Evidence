# Track P #2338 retained-branch Array position proof

This archive records C repair request 7862366101 on Draft #2342. The three
lines of raw/local-pin.txt identify the public head, tree and sole parent.
raw/public-pr-body-get.json, raw/public-refs.txt and
raw/synthetic-commit-get.json record the public PR, base and merge identity.
The full-index and follow-up-only diffs are raw/public-array.diff and
raw/repair-only.diff. The public source/test commit is in NewLang_Compiler.

first/ holds P-authored fixed sources. raw/original-bound/ and
raw/original-more/ retain the initial outcomes on ab285931. The first syntax
attempt and its ASSERT-CONDITION-PROFILE rejection are in raw/original/.
raw/final/ distinguishes the three failed other-span proofs from six passing
same-loan and literal-proof controls. raw/final-native-summary.json records
24 strict GCC/Clang O0/O2 runs on the six passing controls. The added
Option payload IF comparison stops at P6-JOIN-PRECISION on both old and new;
it is not claimed as accepted. The public independent R original and oracle
remain with their owner; raw/public-r-status-get.json is only a public report.

raw/focused-ctest.log records 167 selected tests on the final tree.
raw/address-ctest-confirm.log and raw/undefined-ctest.log record the focused
sanitizer tests. raw/new-branch-rollback.log and
raw/new-branch-named-fault.log record the new source's OOM and no-clobber
sweeps. raw/frozen-opt-in/ records 24 old/new byte-identical opt-in checks.
raw/order-replay-final/ records the P-authored original evaluation-order
reproducer; its C bytes match the earlier fixed version. The complete
Required run is delegated to natural Draft CI. At handoff, CI was running,
as recorded in raw/public-ci*.json and raw/public-jobs-summary.json.

The preceding repair was independently restored from
https://github.com/wakairo/NewLang_Evidence/tree/2539a8a9efd797c86324f85d4ac5d988496db30a/p2338-array-value-boundary .
Run `python3 -B verify-evidence.py check .` from the restored member directory.
