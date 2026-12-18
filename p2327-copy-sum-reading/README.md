# P #2327 Copy products in closed sums

Protected main and original measurements use 2731918a4cb05f3b12f568d6c6a84612ff761d94.
The published Draft #2330 uses b1632d75abcf9376c0aa432e6955d921834d91f3.
The byte-exact §26.1 Reading/Sample example, the separate executable entry
and the original pre-edit oracle are under first/. The baseline exit codes,
stdout, stderr and named-output observations are in raw/first/.
Intermediate observation records are separate from raw/final/.

The final local selection is 59 CTests with GCC Release, 7 with Clang
ASan/LSan and 7 with Clang UBSan. The native runner also used strict
GCC and Clang O0/O2. Check raw/normal-selection.json and the corresponding
sanitizer selection records for the exact cohorts.
The first p2324 integration failure is preserved in raw/normal-focus-first.log.
It targeted the first type layout assertion, which now belonged to a product.
The subsequent run specifically perturbs the sum layout assertion.
The old emitted C and final layout ordering remain available for comparison.

raw/public-identity.json records the Draft and initial natural CI identities.
raw/final.diff records the exact full-index diff. Test sources and compiler
sources are also reachable at the public PR head. This archive contains the
Track P observations. The toolchain/compiler hashes identify locally run
binaries, which can be rebuilt from their respective pins.

To verify the complete restored member set, run
`python3 -B verify-evidence.py check .` from this directory.
