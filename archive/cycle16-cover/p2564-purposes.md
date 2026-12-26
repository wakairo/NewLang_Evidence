368 different programs with LiveTail

| old | new | runs | programs |
| --- | --- | --- | ---: |
| accepted | accepted | clean | 184 |
| refused | refused |  | 157 |
| refused | accepted | clean | 23 |
| accepted | refused |  | 4 |
- tests/fixtures/live_tail_custody.nl: old accepted, new CUSTODY-TYPE-PROFILE 
- tests/generated/p2193/09b84251aa29.nl: old TRANSPORT-CALL-PROFILE, new accepted clean
- tests/generated/p2193/3c788ef80a06.nl: old TRANSPORT-DEFINITION-PROFILE, new accepted clean
- tests/integration/spec_snapshots/live_tail_custody.nl: old accepted, new CUSTODY-TYPE-PROFILE 
- tests/p1236/sources/N-current-as-old.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1236/sources/N-equal-bits-literal.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1236/sources/N-equal-current-as-old.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1236/sources/N-foreign-original.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1236/sources/N-sibling-write.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1248/sources/N-current-as-old.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1248/sources/N-terminal-sibling.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1248/sources/U-direct-new-call.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1248/sources/U-mixed-RETURN-helper.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1253/sources/N-current-as-old.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1253/sources/N-terminal-foreign-original.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1253/sources/N-terminal-other-field.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1253/sources/U-prefix-IF-postlude.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1253/sources/U-prefix-mixed-RETURN.nl: old P14-LOOP-PRECISION, new accepted clean
- tests/p1272/sources/N-no-T.nl: old HEAP-LINK-FIELD-PROFILE, new accepted clean
- tests/p1272/sources/N-write-base.nl: old HEAP-LINK-FIELD-PROFILE, new accepted clean
- tests/p2199/fixtures/LT-same-false.nl: old accepted, new P13-JOIN-PRECISION 
- tests/p2199/fixtures/LT-same-true.nl: old accepted, new P13-JOIN-PRECISION 
- tests/p738/missing_initial_some.nl: old P208-CALL-HEAD-VALUE, new accepted clean
- tests/p738/wrong_initial_target.nl: old P208-CALL-HEAD-VALUE, new accepted clean
- tests/p778/external_r776/negative_stale_link.nl: old P208-CALL-HEAD-VALUE, new accepted clean
- tests/p778/external_r776/negative_two_t_nominals.nl: old P208-TYPE-PROFILE, new accepted clean
- tests/p990/sources/negative_bad_branch.nl: old P6-JOIN-PRECISION, new accepted clean

3853 changed programs, from 184

| old | new | runs | programs |
| --- | --- | --- | ---: |
| refused | refused |  | 3480 |
| accepted | accepted | clean | 280 |
| refused | accepted | clean | 93 |

refused by the old rules, accepted by the new: [('P193-DEFINITION-ORDER', 22), ('P208-CALL-HEAD-VALUE', 19), ('P208-DEFINITION-RETURN', 19), ('P3-UNKNOWN-PROVENANCE', 13), ('ALLOCATED-CARDINALITY-PROFILE', 12), ('ALLOCATED-CAPTURED-JOIN-PRECISION', 4), ('P14-LOOP-PRECISION', 2), ('P219-FORK-ENTRY-PRECISION', 1), ('ALLOCATED-CLOSED-WORLD-PRECISION', 1)]
