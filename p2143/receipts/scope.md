## Scope

One checked lexical `if` control path evaluates the real Bool once, renders only executed block items and routes each normal result or Return to its own continuation. The existing plain-call graph now carries both `u8` and `usize` normal selections through typed actuals, local Copy and results. Existing field cases still use the actual field, loan, current/old and exit-world receipts. The selected plain graph admits two normal scalar arms. Arbitrary terminal tails, Bool-valued IF in the plain-call graph, arbitrary effectful calls and new ownership or ABI rules remain outside the increment.

## Production replacement

- The ordinary u8 binding's duplicated ternary and arm-local statement writers were removed from `v0_emit_node`.
- The registered quantity-to-u8 helper's separate `predicate_emit_return` and `predicate_emit_binding` paths were deleted together.
- The dedicated `emit_if_field` renderer, `copy_or_field_if` split and field/Return admission wrappers were deleted. Shared selection uses the existing distinct normal-field and Return replay validators and the original-carrier check.
- The prior pure call-graph emitter stays for ordered actual staging inside expressions and borrows the same checked arm decomposition. No new independent Production entry or proof issuer was added. The previously retired P2140 usize-special case is excluded from the count.

## Current regressions and history

The current value and field suites replace the P2140, P718 and P2099 runner entry points. The P1654, P2077 and P584 current rewriting adapters were removed. P1117 now registers a direct current test, and P1900 has a direct current runner. The frozen C220 adapter stays in the historic P1123 cohort. The P1623 projection stays for its separate typed-formal responsibilities and shares the native scalar observer.

The base's original sources, oracle, historical runners, digests and results remain recoverable. The original runner blobs were read independently from GitHub and compared with Git. The current tests preserve genuine type, arity, lexical and effect refusals, terminating-tail containment, named-output preservation, target guards, field origin and rollback. They positively trace the legal former refusals and actual branch/call/Copy order, including equal-valued versus distinct actuals.

The first P input collided with an established name at CHECK. The name-only correction showed CHECK 0 / C17 4 with zero output. The mixed-type neighbor stayed CHECK/C17 3. The complete predecessor GCC run preserved six stale expectations as RED. Those were addressed by test changes after the production commit. [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2143#issuecomment-7469168855) · [Provisional independent contract](https://github.com/wakairo/NewLang_Compiler/issues/2143#issuecomment-7469208797) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2143#issuecomment-7469255417) · [Gate 0](https://github.com/wakairo/NewLang_Compiler/issues/2143#issuecomment-7469347272)
