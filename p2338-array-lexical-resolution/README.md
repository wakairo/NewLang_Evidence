# Track P #2338 ordinary call resolution with fixed Arrays

Draft #2342 was advanced from e7d7ff1969ca1a4abb3523a00bce1cf5d2557adf to
ce890d91d3760910af80397be094c5d74dbc82cf on adopted main
a1b7c55afcd6232f9d630ee051df6be8d72d2c08.

first/ contains the independently authored P inputs and their manifest.
The initial observations, intermediate retained-body stop, requalified
results, frozen opt-in parity and output preservation are in raw/.
The first joined fixture used Bool literal spellings and reached an unrelated
name refusal in the old driver. The checked comparison fixture isolates the
Array join itself. The first focused final CTest invocation lacked a parser
test executable. The invocation and the exact missing test rerun are preserved.

raw/repair-only.diff and raw/public-array.diff use full-index Git differences.
raw/public-pr-get.json, raw/head-commit-get.json and raw/synthetic-commit-get.json
record the remote identity. raw/public-ci-runs.json and the per-run jobs record
the first naturally triggered run of the exact public target.

The private first-order reproducer and the complete emitted C remain in the
P work area. raw/qualify-receipt.log records a byte-identical regeneration of
the previous repaired C and the new native replay. The
[preceding repair archive](https://github.com/wakairo/NewLang_Evidence/tree/deabe159e2d97416fe7dc36cd66ed6a4c18e431a/p2338-array-ordered-actuals)
retains the earlier release, stop and qualification provenance.

Run `python3 -B verify-evidence.py check .` to verify every restored member.
