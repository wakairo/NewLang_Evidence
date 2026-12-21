# P2412 borrowed MATCH repair evidence

- [C repair release](https://github.com/wakairo/NewLang_Compiler/issues/2412#issuecomment-7911689294)
- [P repair ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2412#issuecomment-7911740333)
- [V1 evidence](https://github.com/wakairo/NewLang_Evidence/tree/73d5ae6b14e6724afa0fb6be9474529edcbc4360)

V1 is `6b27f239bfdb19abd76081bfbfffd5b7a6d066d2`. The original P-owned sources under `first/` are byte identical to the archived V1 comparison. The direct source passed V1 CHECK, C17 and strict GCC O0/O2. The same payload read in the helper gave V1 CHECK 3, C17 3 and zero stdout with SUM-BORROWED-MATCH-PROFILE. Both sources now pass on the repair. The R source remains separate.

The repair evidence covers active installed occurrence and child scope back to the same root, then eligibility from its direct lexical loan or its checked formal. Public owned inspection observes the root placement and incarnation, the payload's live variant occurrence, parent and child scope, mode, and the actual copied value delivered to the caller. The nested/writable siblings and the preservation cases are in `trial/` and the committed test runner.

There are five P2412 and 39 neighboring Release CTests. GCC and Clang/UBSan strict native O0/O2 pass the 16 positive sources. The 12 negative controls preserve empty stdout and both named-output states. Borrowed MATCH OOM/rollback and named-output fault injection have ordinary CTest entry points. The local compiler was built in GCC Release. Clang/UBSan here tests generated C. Whole-Array read has the same LOCAL-READ-PROFILE stop on both versions.

The exact base, HEAD, tree and parent are pinned in `raw/`. The full-index repair diff SHA-256 is `6c656099779f6210dc5b26f7f244ff207c7582fa29180f769fbfda2f65b6d100`. The combined diff SHA-256 from `a892bbd` is `4f240dfe33f4548b26fee72b3fb0fd907c0d0f87793bbe7fab9833b4306f3bb0`. The trial merge with #2411 produces `16c1a17ec7f7a4f92c81cf8969dc2653f52d6f65`, recorded as a Git-only comparison. Local qualification is for the standalone repair.
