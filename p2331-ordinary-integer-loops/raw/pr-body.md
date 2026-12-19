## Scope

Implements the finite ordinary integer loop and widening scope in #2331 on Pank Minus 0.8.

- The same checked loop header and C17 lowering cover `u8/u16/u32/u64`, `i8/i16/i32/i64` and `usize`. Initializers and Continue actuals evaluate in source order. Continue replaces the carries after all actuals have been evaluated. An actual Break supplies the normal value, and an explicit Return keeps its function exit. Each terminating iteration or arm checks that its real exits close its own locals.
- Fixed-width arithmetic reuses the range inquiry for the originally evaluated operand. A value-preserving conversion transports ordered endpoints only when the full source interval fits the exact target type. Direct, block, and immutable Copy forms use the checked producer and existing guard and loop facts. The existing scalar `usize` observer cohort keeps its qualified plan.
- The separate diagnostic commit names the Deferred sum-member rule in §16.4. The pure selector and its ordinary call, product and closed-sum transport are exercised together.

## Initial observations and final tests

- The frozen public `u32` loop first stopped at CHECK. The exact `usize break i` sample first stopped at C17. The naked `u8` to `u32` widening expression first stopped on arithmetic precision. The final executable widening sibling retains the same `g` definition and observes `g(255) == 256`.
- The native matrix covers all nine types, signed decrease, zero iterations, mixed carries and both Continue edges, actual Return versus Break, initializer order, and the `u64`/ `i64` limits. The composed program observes `Accepted(0,0)`, `Accepted(4,4)` and `TooMany(5)`. Adjacent overflow, incorrect carry or Break type, invalid lifetime, unrelated and changed values, and Deferred cases check zero stdout and named-output preservation.
- The current P1123 control observes the returned byte `199`; its frozen runner, source and oracle stay byte-identical. P2287 observes `2` and `0` for the fixed-width header cases. The P2297 local-guard mixed and same-type controls observe `2` after three subtractions. Their adjacent unit and Bool boundaries retain their prior decisions.
- Focused frontend CTest, strict GCC and Clang C17 at O0 and O2, ASan/LSan, UBSan, CHECK rollback and named-file fault sweeps. The original FIRST, baselines and exact output observations are indexed in #2331.

The workload uses a single active loop with ordinary integer carries and finite guard structure. The runtime target is the configured native ABI. Nested loops, modular carries, new Bool literals and Deferred product members are outside this release.

[P FIRST and initial diagnostics](https://github.com/wakairo/NewLang_Compiler/issues/2331#issuecomment-7857995957)
