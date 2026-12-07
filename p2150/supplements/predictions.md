# Supplement after semantic checkpoint, before running these cases

- nested: exact Route Copy forwarded to another ordinary formal; 147 returned, caller 147/26. CHECK and pure C17 expected.
- local-update: formal own field changes to 58 and returns it; caller keeps 147/26. Ordinary CHECK expected, C17 pure walker expected to reject before output.
- unit: use the formal for a field read, use original again after an ordinary unit call. CHECK and C17 expected, values 147 and 147/26.
- unused-bad-field: FIELD-UNKNOWN-FIELD before any dynamic call even though main never calls the faulty declaration.
- different-nominal: exact type mismatch if two ordinary nominal declarations are source eligible together; otherwise their existing parser/source fence must precede the call refusal.
