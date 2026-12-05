# Track R FIRST oracle

The independent source semantics authorities are Issue #2138 and the exact
Draft17.46 selected by CURRENT_SPEC at c9f1642294b6e8f766845f635a838dc7cc46a938.
C clarified that u8/usize and unit completion are the implementation trial;
case 06 (unit formal) and case 07 (modular arithmetic) are peripheral source
controls. Their acceptance predictions concern the canonical source.

Under §§7.1, 13.5c and 18.1–18.5, evaluate each actual completely
left-to-right, copy a Copy binding on value-use, and bind the actual value
to the corresponding fresh formal. Collect same-unit function signatures
before checking bodies. Resolve direct call names lexically under §21.8,
with a single selected exact signature, exact arity and matching types.
Ordinary scalar values require no borrow or authority. A tail expression
supplies the declared result when the body completes normally. A missing
tail produces unit. An explicit return supplies one exact result and
terminates the enclosing body (§§19.1 and 27.9). The semicolon on an
expression statement discards its visible Discardable result (§§4.2–4.4,
19.1). The actual argument survives via ordinary Copy.

| Case | Canonical input | Expected first layer or observation |
| --- | --- | --- |
| 01_entry_tail | Accept | CHECK succeeds; unit entry has ordinary completion |
| 02_copy_identity | Accept | CHECK succeeds; pass_sample(43) returns 43 and repeat_sample(218) returns 218; repeated use leaves payload live |
| 03_ordered_actuals_typed | Accept | CHECK succeeds; forward calls, lexical tail and explicit return, ordered nested actuals and typed Copy reception |
| 04_ordered_actuals_inferred | Accept | CHECK succeeds with the same values as 03, using inferred local bindings |
| 05_different_widths | Accept | CHECK succeeds without coercion; wide_observation() returns usize 30107 and select_wide(12,40961) returns usize 40961 |
| 06_unit_argument | Accept as peripheral control | CHECK succeeds; unit_observation() returns u8 91 and supply_unit() completes with unit |
| 07_modular_actuals | Accept as peripheral control | CHECK succeeds; increase_residue(250) gives 13 modulo 256, so modular_observation() returns m8 252 for 13 minus 17; reversal would give 4 |
| 08_missing_actual | Reject | Semantic CHECK at keep_second in observe_east; one actual for two formals |
| 09_surplus_actual | Reject | Semantic CHECK at observe_east in main; one actual for zero formals |
| 10_wrong_actual_type | Reject | Semantic CHECK at select_wide in wide_observation; second actual u8, second formal usize, value fits both |
| 11_wrong_binding_result | Reject | Semantic CHECK at the declaration of result in main; reverse_select returns u8 and the destination is usize |
| 12_discarded_required_tail | Reject | Semantic CHECK of observe_east normal completion; making answer a statement leaves unit where u8 is required |
| 13_wrong_explicit_result | Reject | Semantic CHECK at wide_observation's explicit return; take_narrow returns u8 where usize is required |
| 14_unknown_target | Reject | Semantic name resolution at keep_frist in observe_west; no lexical target |
| 15_noncallable_shadow | Reject | Semantic name resolution/applicability at keep_second in observe_east; nearest binding is the scalar u8 value 31 |

Case 03/04 result and ordering oracle:
- observe_east retains seed 53 after relay_cell(seed) initializes copy 53.
  Its first actual prepare_west(seed) completes with 53. Its second actual
  evaluates relay_cell(copy) as 53 and prepare_east(53) as 167. Then
  keep_second(53,167) yields 167. The following discard of keep_first(167,53)
  leaves answer 167 available for the normal return.
- observe_west evaluates prepare_west(79) as 79 before prepare_east(19)
  gives 167, then keep_first(79,167) returns 79 explicitly.
- Entry passes (167,79) to reverse_select. That body calls
  keep_second(79,167) and keeps 167, discards keep_second(167,79) and then
  returns 167. It uses both formals twice. A native scalar probe can also
  use reverse_select(228,34), keep_first(31,207) and keep_second(31,207),
  whose expected results are 228, 31 and 207.
- Reversed/duplicated/default actual-to-formal mapping is distinguishable by
  these values. Source semantics prescribe first actual completion before
  the second. The pure scalar routines have no source-visible order effect.
  Structural C17 evidence can show a sequence when present. A unit process
  exit alone cannot establish argument positioning or native evaluation
  order, and an equivalent elimination of pure evaluations is permitted.

Layer protocol and native predictions:
- Collect the exact CHECK exit status and separate stdout/stderr. Try the
  existing C17 output CLI separately with new, unique destinations. Keep
  exact C bytes and original status/stdout/stderr when reached.
- The untouched accepted C17 translation unit should compile under a
  strict C17 invocation, and its unit entry should exit 0 with empty stdout
  and stderr. Record strict flags including warnings and -Werror separately
  from ISO C17 dialect conformance if the former blocks native execution.
- If a separately authorized calibrated derivative is needed, preserve the
  emitted unit first. For scalar observations use a separate C translation
  unit that includes its exact bytes under an entry-name macro and appends
  a host main containing the scalar checks above, for definitions exposed by
  those bytes. A derivative must be identified and hashed, with raw compiler
  and execution evidence separate. Absent accessible helper definitions,
  leave the native scalar probes NOT_RUN and qualify the original unit run.
  No native probe changes the NewLang source or the emitted C body.
- Reject cases should exit nonzero in CHECK for the specified reason. C17
  must also exit nonzero with no file created at an absent destination. If
  the CLI offers an output-file destination, repeat with a separate decoy
  sentinel and compare its exact bytes. Native is NOT_RUN for a rejection.
  An earlier unsupported syntax/feature failure is a coverage gap, even
  when it prevents output. Stop affected execution promptly at the first
  wrong acceptance, wrong-code/UB, output rollback/no-clobber failure or
  evidence/independence failure. Keep original evidence and mark later
  commands or cases NOT_RUN if stopped.
