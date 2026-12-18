# #2316 pointer storage repair | P evidence

This is the follow-up to the original #2316 Evidence at commit
`830d33a5859139cc056c86d727648398e065147e` on
`archive/p2316-integer-ref-helpers-20261218`. The original archive is
unchanged. The old public compiler head was `0f3e847abcce898b8adccccba5591fcad358e141`.

`raw/old-measure.json` and `raw/first-inputs.sha256` freeze the first
independent P comparison at that old HEAD. `raw/block-ended-old.c` is
static evidence only and was never compiled or executed. The new tested
fixtures are in `tests/p2316/pointer-lifetime/`, byte-identical to the
published compiler tests.

`raw/repair-proof.md` explains the backend lifetime predicate, positive
and negative results, remaining limitations and unexecuted gates.
`raw/final-local-pin.json` has the exact local head, tree, parent,
full-index diffs and selected CTest counts. `raw/public-pin.json` holds
Draft #2318 identity, synthetic tree/parents and naturally started CI IDs.

The `raw/final-*` files hold local frontend-only CTest logs and JUnit
receipts on that final tree. GCC and Clang O0/O2 direct source results are
in `raw/pointer-storage-*.log`. The complete Required CI matrix is hosted.
No independent R source or oracle is included.

Run `verify-evidence.py check .` here to check every archived byte.
