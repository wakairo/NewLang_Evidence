# `Ticket::Vacant` and the `Held` arm

At `9a483d431f39f4a5675724f19b1f47f875be832e`, `actual-vacant-minimal.nl` stops at `finalize_domain(original)` with `P3-DEAD-DOMAIN`. The real `Vacant` value has no Domain payload. The result of the transparent relay still has the original variant and package.

`function_match` forks a snapshot for each source arm and `function_arm` constructs the hypothetical other variant inside its fork. `alternative_payload` gives a `LifetimeDomain` binder its type and an affine obligation. The package has a zero `.domain` because there is no actual payload. The existing `unreached` arm rule adds temporary roots only for link pointers, marks them unreached, prohibits ending those roots, and forgets those roots before saving the arm. A `LifetimeDomain` binder does not enter that path. `finalize_domain` requires an actual nonzero live Domain and rejects the hypothetical binder during CHECK.

The snapshots and selected-variant replay already provide the structure to separate static arm checking from actual state. A possible further implementation needs a proof of discharging the incoming hypothetical affine payload in its isolated arm, with distinct handling when validating saved arms for C17. A type-only package currently fails the existing C17 Domain identifier check as well. The definition-time symbolic formals are confined to an isolated definition world and do not supply native authority. Actual `Held` executions still need their selected live original, any affected roots and loans, and normal frame and exit checks under §§26.11–13, 26.24–26.26. This analysis uses the existing snapshots and does not require a second source of runtime Domains.

## Source locations

- `src/semantic_check.c:13900` and `:9474` for hypothetical payload construction.
- `src/semantic_check.c:15676` and `:16078` for the unreached link-specific path.
- `src/semantic_check.c:1634` for the Domain decision, and `:16291` and `:16384` for real selected-owner replay.
- `src/semantic_check.c:19521` and `:8636` for symbolic definition isolation.
- `src/c17_copy_call_internal.h:175`, `:1872`, and `:1897` for Domain identifier and saved-arm verification.
