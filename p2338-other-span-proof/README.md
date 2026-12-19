# Track P #2338 fixed sibling span proof

This is P's own evidence for C repair 7862765928 and clarification
7862801456. The source and tests are published in NewLang_Compiler Draft
#2342. The exact public identity, 62-path main diff and 7-path repair diff
are in raw/public-pr-body-get.json, raw/public-commit-after-push.json,
raw/final-main-full-index.diff and raw/final-repair-full-index.diff.

first/ contains the fixed P-authored sources and perturbation corpus.
raw/original* and raw/short-original preserve the old first results, P7
diagnosis and output-preservation checks. The independently private R
original and oracle are absent. raw/final-normal-ctest.log records 8/8,
raw/final-focused-ctest.log records 10/10 selected existing tests,
raw/final-address-ctest.log and raw/final-undefined-ctest.log record
3/3 each. The longer initial ASan fault run was interrupted and is
retained in raw/address-ctest.log and its disposition; final fault tests
use the smaller source, including OOM and no-clobber sweeps.

All ten natural PR jobs had started at the recorded handoff snapshot.
The full Required run is delegated to CI. The prior repair's evidence
was independently restored from NewLang_Evidence commit
d6cd4120ab1d1b3ba9357af88bb3277a6b161222. Run
`python3 -B verify-evidence.py check .` in this restored directory.
