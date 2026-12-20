# P #2383 evidence

FIRST used protected main f177cf55614c02bb3a6e9a1146c23383dbaa4fc7
and the unmodified inputs published by V in #2379 comment 7882151369.
GCC 14.2 Release with NEWLANG_FRONTEND_ONLY=ON. The compiler SHA-256 was
945775143d2ba53b70c2b25f6f2e0b75ea222f3923c17ad0370689c522990d20.
The scalar first CHECK exited 0 and C17 exited 4. The sum first CHECK
exited 3 and its C17 was unrun. Native was unrun in FIRST.

The initial private emitter's C was rejected by strict GCC. The failed C
and diagnostics are under first-private-strict. No binary was run for
those two failures. The published candidate separates the branch
temporaries from the allocation MATCH result.

Qualification is for 985e60d7a48bf5f759b9e91ffa87c0bc1fddd595 in Draft
https://github.com/wakairo/NewLang_Compiler/pull/2387. The CTest log is
GCC Release. runtime-sanitizers.log covers the generated native C with
ASan and UBSan. The backend and test definitions are in production.diff.
