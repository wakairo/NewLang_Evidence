# P #2383 repair evidence

The base is `f177cf55614c02bb3a6e9a1146c23383dbaa4fc7`. V1 is `985e60d7a48bf5f759b9e91ffa87c0bc1fddd595`. The follow-up was pushed at 11:07:14 UTC on December 20, 2026. The GitHub identities and initial job observations are in `public-identity.json`.

- `first/` preserves the V1 executable, inputs, and raw CHECK and C17 observations. The bool diagnostic was compared with precisely the same input on the base. The independent R inputs and results stay with R. [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2385#issuecomment-7885350777)
- `neighbors/` records separately chosen variations of the arithmetic, IF, type and resource life cycle. A first wide-input perturbation used an unbounded symbolic formal. CHECK rejected it. The comparison was repeated with exact and guarded input. The prior measurements and local script assertions are in `neighbors-first/` and `neighbors-second/`.
- `ctest-final.log` covers all 59 focused tests after rebuilding the fault harness used for named-output tests. `injected/` additionally exercises the new read-add, payload-add and value IF inputs with the existing proof, CHECK rollback and output fault harnesses. `native-sanitized.log` instruments generated C with ASan and UBSan.
- The review traced the sealed BODY, lexical ARM origin, exact normal result and owned post-state. The new emission carries the already evaluated operand values and materializes only the chosen IF result. The existing one-origin release checks are reused. Extra contrasts include operand order, immutable copies, nested IF, wide payload with a range assertion, an overflowing u8 result, and an unbounded u16 result.
- [P memo c61ebba](https://github.com/wakairo/NewLang_Evidence/blob/c61ebba498ee95ada86b123968c66538811f5ca9/TRACK_P_MEMO.md) guided the baseline discrimination, related entrances and outcomes, negative cases, and focused local selection. Full compiler validation runs on natural hosted CI.

[REPAIR ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2383#issuecomment-7885388104) · [REPAIR FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2383#issuecomment-7885411609)
