# C comparison of loop admission at PR #2298

Protected main c6ff814902310d1c22f786c1105f7122059e8738 and public HEAD 691d3aef5499105be6ec0ce2729a87947b83a894 were fetched over HTTPS and built in distinct T2231 launcher runs with GCC 14.2.0 Release, LLVM disabled. The C comparison is separate from R's independently authored inputs.

- one: base CHECK/C17 3/3; head 0/0, strict native O0/O2 success, final value 3.
- extra: a separate ordinary usize slot before the tracked slot yields CHECK/C17 3/3 on both pins. With a matching assertion each iteration, both pins are 0/0 and strict native O0/O2 passes.
- The exact F u16 function and the wrapped call have 3/3 on both pins. The u16 slot is outside control.c flat(), so general header creation fails. The original static conclusion is corrected on #2295.
- The unit-slot contrast adapted from F after CODE-FIRST is base 3/3 USIZE-SUBTRACTION-PRECISION, head 0/4 V1-BACKEND-UNSUPPORTED. It uses a local comparison independent of the new induction. Every C17 refusal was checked for empty stdout and named output preservation.

The later F variants use the same two pinned binaries. See the [C correction](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766427763), [F erratum](https://github.com/wakairo/NewLang_Compiler/issues/2295#issuecomment-7766504503), and [scope repair](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766344915).
