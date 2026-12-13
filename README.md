# Trial 18 Gate 0 evidence

Owner C/V, Compiler Issue #2222. This archive contains the exact public input copies, the original CHECK and C17 stdout/stderr/status, named-output refusal records, and the first and corrected public read-only source-issued owned observers. The raw output names map directly to the labels in FIRST and RESULT. The nonempty named.c copies are the pre-existing sentinel bytes verified after execution. Named-absent destinations were verified absent during the run. All files are scoped to the benign Route 7 scalar compiler conformance cases.

- Fixed Compiler commit c102ded59ce67654fa6d78c4762cc347ffa35e15.
- Fixed source tree 4642b7d0aabf943d66a1befda8336db3e49836f6.
- Draft17.49 blob 37c4532793647b7c6567bb2d1c17bd9e35be2e46.
- First and final public report https://github.com/wakairo/NewLang_Compiler/issues/2222#issuecomment-7669954766 and https://github.com/wakairo/NewLang_Compiler/issues/2222#issuecomment-7670049494.
- Unmodified frontend Release executable SHA-256 5e3ab5e8d71c1c33642fe7d4a4a6d361c3f8943806c4a055a47735ee64cc4a91.
- Release frontend build used CMake 3.31.10 and GCC 14.2.0 in a Git-verified public archive projection.
- Direct source oracle is one Change to the original child, old 39, current 171, sibling 226, closed scope and use of the displaced value. Current CLI source/CHECK passes, first refusal is at C17 admission, and direct strict/native and compiler allocation-failure injection were not run.
- The first local observer additionally required a numeric value ID to survive Copy. Its exit 1 is an observer-only result. The corrected observer follows binding/use identity and checked scalar values and exits 0.

Reproduction commands for the compiler are in FIRST. For the owned observer use the pinned Compiler source tree as `source/`, the exact production static libraries from that build as `build/`, and compile each observer source using the same command below in place of `direct_owned.c`. The probe is a read-only consumer of public checked node and semantic views.

```sh
cc -std=c17 -Wall -Wextra -Wpedantic -Werror -O3 -DNDEBUG \
  -Isource/include -Isource/tests/support observer/direct_owned.c \
  build/libnewlang_semantic.a build/libnewlang_diagnostic.a \
  build/libnewlang_checked.a build/libnewlang_parser.a \
  build/libnewlang_diagnostic.a build/libnewlang_syntax.a \
  build/libnewlang_lexer.a build/libnewlang_source.a -o direct_owned
./direct_owned source/tests/p2208/replace-bound-control.nl
```
