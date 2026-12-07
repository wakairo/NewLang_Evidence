## Scope

Implement the exact by-value formal for an already-selected plain nominal Copy record with two u8 fields. Ordinary definition checking gets its own typed unknown member packages. At an actual call the existing Copy result binds to the corresponding fresh formal and member places, with cleanup at the function boundary. The shared ordinary C17 Copy planner validates the retained invocation world and emits value parameters. Actuals and constructor members are evaluated in source order.

The measured C17 lane covers named and constructed actuals, reversed member order, two actual positions with distinct originals, repeated and nested forwarding, projection and whole-pattern receiving, ordinary scalar tail or explicit Return, and a unit consumer. The caller can still read its original fields. A local write loan into the callee's copied formal passes CHECK and reaches the existing C17 refusal before output. Applied nominal family signatures, new public authority and the #2116 work remain outside this release.

## Evidence

The unchanged Draft17.46 base parsed the frozen positives and reached CHECK 3 `P8-SIGNATURE-PRECISION` during signature registration. After the signature and typed-package change, the same positives passed CHECK and first stopped at C17. The final candidate uses the common Copy lowering and actual sealed package. Wrong scalar actuals and unknown fields, including in an uncalled definition, are rejected at their actual checks. The differently typed record control hits the existing separate declaration fence. Refusals emit zero C bytes and preserve the named output.

The previous scalar control emits identical C bytes. The regression observes actual member values, independent placement, formal end, caller values and runtime evaluation order. The ordinary rollback sweep covers 510 registration and 279 CHECK allocations. The CTest setup correction adds the missing existing companion binary to the local build list with identical candidate source.

The exact candidate passed 23 selected CTests in each of GCC Release, Clang ASan/LSan, and Clang UBSan. Strict GCC and Clang C17 at O0 and O2 passed 32 runs including the scalar control. Nine reached CLI allocation failures preserved the existing output and a healthy retry produced identical bytes.

[General sub-row](https://github.com/wakairo/NewLang_Compiler/issues/2150#issuecomment-7474188285) · [Independent minimum contract](https://github.com/wakairo/NewLang_Compiler/issues/2150#issuecomment-7474188695) · [Frozen FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2150#issuecomment-7474189280) · [Gate 0](https://github.com/wakairo/NewLang_Compiler/issues/2150#issuecomment-7474202714)

Refs #2150.
