# Track P #2338 Array values across scoped writes

This archive records the repair of Draft #2342 requested in C comment
7861832373. The three lines of raw/local-pin.txt identify the public head,
tree and sole parent. The base, PR refs and synthetic merge are recorded in
raw/public-pr-get.json, raw/public-refs.txt and raw/synthetic-commit-get.json.

first/ preserves the independently written inputs. raw/legacy-original/ and
raw/append-original/ record the first CHECK and C17 results from ce890d91.
The initial broad guard reaches more than one child at definition checking.
The narrower offset and Copy cases instead reproduce the failure at the
subsequent call. raw/append-final/ contains the final four strict native runs
per positive and the output preservation checks per negative. The two tracked
regressions are byte-for-byte the corresponding first/ members. The exact
public diff and follow-up-only diff are raw/public-array.diff and
raw/repair-only.diff. raw/qualify-final.log records the unchanged frozen
opt-in results and the byte-identical order-reproducer C without including its
private source. The independent R sources and oracle remain with their owner.

raw/focused-final.log and the CTest inventories identify the local coverage.
The local checkpoint records the P2277 probe build failure from a helper
signature change. The final tree retains the existing probe signature and
runs that test. The complete Required run is delegated to natural Draft CI.
Its exact event, run and job identities at handoff are in raw/public-ci*.json
and raw/public-jobs-summary.json.

The preceding repair was independently restored from
https://github.com/wakairo/NewLang_Evidence/tree/9020b9ca49128f9dbf37c4040e607a63bc723825/p2338-array-lexical-resolution .
Run python3 -B verify-evidence.py check . from the restored member directory.
