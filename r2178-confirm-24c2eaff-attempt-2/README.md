# Track R2178 confirmation attempt 2 on 24c2eaff

The frozen suite was independently executed again on the same R-only Cloud
and apparatus, on 2026-12-11 from 11:29:28 to 11:29:49 JST. This used one of
the remaining two confirmation attempts. The existing exact-HEAD and
baseline Release binaries were reused after verifying their SHA-256 hashes.
The candidate was `24c2eaffc79880296379b837ba91b74caa89b63e` (tree
`35649057ba4daa59128beb957ea9e75c7132148e`), the base was
`ec18dc28ae091e325b02a24bcb035508ba17b39f`, and all five suite blobs
matched freeze `51daafb81026f24459ba789dda5f5d1d6880ca7c` before and
after. This run used fresh raw outputs, newly emitted C, and a new AST
derivation. The mapping SHA-256 is
`f921b95364133be2252059a7fc1d06b226af2bfb1f2e789057cc6f843aeaddc9`.
It was sealed before values were observed. The derivation SHA-256 is
`d1ed5edc47ff393ad9489903da564b063fe9a965aa5c7c124d9c6e7ac57e10b3`.

**PASS for the Coordination confirmation criteria.** All 53 rows passed
CHECK, C17, GCC and Clang strict C17, native and value/state/exit checks.
Each native compiler observed 156 inputs. OLD and X1/X2 passed. N01, N11
and OLD had byte-identical output against base. Base did not emit C on
the other 51 rows. The frozen runner returned 1 with no STOP. X3's
supplementary register wrapper remained PARTIAL, fragment verified the
wrapped allocation checks, and the X3/X6/X7 project-specific failpoints
were NOT_TESTED. No unsafe acceptance was observed.

The original FIRST and confirmation attempt 1 were restored again from
their existing fixed GitHub commits. All 5,405 and 5,404 re-obtained
members, respectively, passed path, size and SHA-256 verification.

[Coordination release](https://github.com/wakairo/NewLang_Compiler/issues/2178#issuecomment-7607079870)
