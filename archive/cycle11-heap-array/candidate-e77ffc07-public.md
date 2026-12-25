exact values, no failed allocation: 278 of 278 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 278 | 278 | 278 | 0 | 0 | 0 |
| B | 6 | 6 | 6 | 0 | 0 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A Array<u16,3> | 50 | 50 | 50 | 0 | 0 | 0 |
| A P | 44 | 44 | 44 | 0 | 0 | 0 |
| A bool | 47 | 47 | 47 | 0 | 0 | 0 |
| A u32 | 49 | 49 | 49 | 0 | 0 | 0 |
| A u8 | 43 | 43 | 43 | 0 | 0 | 0 |
| A usize | 45 | 45 | 45 | 0 | 0 | 0 |
| B Array<u16,3> | 1 | 1 | 1 | 0 | 0 | 0 |
| B P | 1 | 1 | 1 | 0 | 0 | 0 |
| B bool | 2 | 2 | 2 | 0 | 0 | 0 |
| B u8 | 2 | 2 | 2 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A after-a-choice | 9 | 9 | 9 | 0 | 0 | 0 |
| A allocate-in-loop | 9 | 9 | 9 | 0 | 0 | 0 |
| A both-arms | 9 | 9 | 9 | 0 | 0 | 0 |
| A by-value | 12 | 12 | 12 | 0 | 0 | 0 |
| A count-down | 6 | 6 | 6 | 0 | 0 | 0 |
| A direct | 21 | 21 | 21 | 0 | 0 | 0 |
| A early-return | 9 | 9 | 9 | 0 | 0 | 0 |
| A exchanged | 9 | 9 | 9 | 0 | 0 | 0 |
| A field | 21 | 21 | 21 | 0 | 0 | 0 |
| A field-by-ref | 9 | 9 | 9 | 0 | 0 | 0 |
| A index-from-zeros | 3 | 3 | 3 | 0 | 0 | 0 |
| A length-after-move | 9 | 9 | 9 | 0 | 0 | 0 |
| A length-known | 9 | 9 | 9 | 0 | 0 | 0 |
| A length-through-product | 9 | 9 | 9 | 0 | 0 | 0 |
| A length-two-loans | 6 | 6 | 6 | 0 | 0 | 0 |
| A loop-exit | 9 | 9 | 9 | 0 | 0 | 0 |
| A other-owner-returned | 6 | 6 | 6 | 0 | 0 | 0 |
| A part | 9 | 9 | 9 | 0 | 0 | 0 |
| A part-with-known-length | 6 | 6 | 6 | 0 | 0 | 0 |
| A returned | 9 | 9 | 9 | 0 | 0 | 0 |
| A size limit | 6 | 6 | 6 | 0 | 0 | 0 |
| A size limit+1 | 6 | 6 | 6 | 0 | 0 | 0 |
| A size usize-max | 4 | 4 | 4 | 0 | 0 | 0 |
| A size usize-wraps | 6 | 6 | 6 | 0 | 0 | 0 |
| A size wraps-to-small | 4 | 4 | 4 | 0 | 0 | 0 |
| A two-buffers | 21 | 21 | 21 | 0 | 0 | 0 |
| A two-fields | 15 | 15 | 15 | 0 | 0 | 0 |
| A two-lengths | 9 | 9 | 9 | 0 | 0 | 0 |
| A used-rewritten | 3 | 3 | 3 | 0 | 0 | 0 |
| A zero | 6 | 6 | 6 | 0 | 0 | 0 |
| A zero-after-reuse | 9 | 9 | 9 | 0 | 0 | 0 |
| B length-through-function | 6 | 6 | 6 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A defect:both-released | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:call-while-lent | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:checked-with-the-other | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:copy-one-check | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:copy-other-check | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:double-release | 22 | 22 | 22 | 0 | 0 | 0 |
| A defect:empty | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:end-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:end-twice | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:end-while-lent | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:first-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:first-not-released | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:first-twice | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:helper-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:index-limit | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:last-plus-one | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:leak | 43 | 43 | 43 | 0 | 0 | 0 |
| A defect:leak-at-break | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:leak-at-continue | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:leak-at-return | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:leak-at-second-failure | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:leak-one-arm | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:leak-other-arm | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:length-by-name | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:length-by-name-other | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:length-of-the-first | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:length-of-the-other | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:lent-field | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:limit | 15 | 15 | 15 | 0 | 0 | 0 |
| A defect:move-while-lent | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:not-checked | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:one-arm-moves-one | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:one-field-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:one-field-twice | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other-check | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other-field-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other-length | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other-number | 15 | 15 | 15 | 0 | 0 | 0 |
| A defect:read-again | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:read-the-first | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:read-the-other | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:read-the-released | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-after-call | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-after-choice | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-before | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-the-first | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-the-moved | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:release-while-lent | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:second-leaks | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:span-escapes | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:start | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:use-after-call | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:use-after-choice | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:use-after-end | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:use-after-release | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:use-the-moved | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:used-limit | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:used-not-checked | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:write-after-release | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:zero-assumed | 3 | 3 | 3 | 0 | 0 | 0 |
| A fact:Array<u16,3> | 50 | 50 | 50 | 0 | 0 | 0 |
| A fact:P | 44 | 44 | 44 | 0 | 0 | 0 |
| A fact:bool | 47 | 47 | 47 | 0 | 0 | 0 |
| A fact:u32 | 49 | 49 | 49 | 0 | 0 | 0 |
| A fact:u8 | 43 | 43 | 43 | 0 | 0 | 0 |
| A fact:usize | 45 | 45 | 45 | 0 | 0 | 0 |
| A limit:limit | 6 | 6 | 6 | 0 | 0 | 0 |
| A limit:limit+1 | 6 | 6 | 6 | 0 | 0 | 0 |
| A limit:usize-max | 4 | 4 | 4 | 0 | 0 | 0 |
| A limit:usize-wraps | 6 | 6 | 6 | 0 | 0 | 0 |
| A limit:wraps-to-small | 4 | 4 | 4 | 0 | 0 | 0 |
| B defect:limit | 3 | 3 | 3 | 0 | 0 | 0 |
| B defect:other-number | 3 | 3 | 3 | 0 | 0 | 0 |
| B fact:Array<u16,3> | 1 | 1 | 1 | 0 | 0 | 0 |
| B fact:P | 1 | 1 | 1 | 0 | 0 | 0 |
| B fact:bool | 2 | 2 | 2 | 0 | 0 | 0 |
| B fact:u8 | 2 | 2 | 2 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 284 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 82 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 78 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 70 |
| unsafe | CHECK | semantic | P3-REF-CONFLICT | 18 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 15 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 9 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 6 |
| unsafe | CHECK | semantic | P8-EXIT-DEPENDENCY | 3 |
| unsafe | CHECK | semantic | FIELD-STALE-BASE | 3 |

crash, internal error or wrong result: 0
