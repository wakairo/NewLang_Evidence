# FIRST · source and hypotheses fixed before Gate 0

Base 27ef916c4ad8dc43c599c83557b0750750898184 · Draft17.46 §§18.7, 19.1, 27.3–27.4, 27.9

Selected family is C17 lowering of a checked lexical IF. Three legacy lowering paths are candidates for actual replacement in the common block/condition/normal-value/Return traversal:

1. Main/helper ordinary u8 binding choice in src/main.c, with separately written expression and arm-local block loops. Old legal coverage includes literal, lexical Copy, checked call and record-read condition prefixes.
2. The predicate helper result and early binding routes in src/main.c::predicate_emit_return and predicate_emit_binding. Old legal coverage includes chosen normal value, guarded u8 conversion, and an enclosing named-function Return. Count these together as one candidate.
3. The separate effectful-field branch renderer, src/main.c::emit_if_field. Old legal coverage includes two normal arms with an actual scoped Change and the selected field IF Return forms. The real field/origin/exit-world replays are indispensable leaf evidence. Material terminal-tail containment stays.
The #2142 ordinary usize selection is already general in its private call plan. It is a reference and reuse candidate, not counted as an old special case retired by this trial. Scoped allocation/non-Copy/CHECK alternatives have different identity, ownership and memory-state obligations under the current HOLD. This trial keeps those issuers intact.

Expected path on the exact base:
- byte-actual.nl: CHECK 0, C17 4 with zero stdout and no named output change. Ordinary selected C requires selected keep(19) or keep(71), then that call's second actual keep(83), then take(19,83) or take(71,83), copied values 19 and 71. No evaluation of the other arm.
- entry-byte.nl: CHECK 0, C17 0, lexical Copy of selected 39.
- mismatched-arm.nl: CHECK rejects mismatched normal arm types, followed by no C or named output change.
- Adopted source tests/p1890/source/roundtrip-in-range.nl: CHECK 0, C17 0, conversion result 254.
- Adopted tests/p713/both_true.nl: CHECK 0, C17 0, same drive field 111 to 205 with old 111 and coast 42.
- Adopted tests/p718/return_false.nl and continue_false.nl: CHECK/C17 0, selected Return really exits and the normal-only readback is unreachable on that edge. Existing terminal single Change is legal where its receipt proves it. Keep the zero-write Return controls independently.
- Adopted tests/p2140/inline.nl: CHECK/C17 0, selected quantity 511 or 23 as middle actual in evaluation order; tests/p2140/terminating-arm.nl: CHECK 0, C17 4, no emission.
