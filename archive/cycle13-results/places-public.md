exact values, no failed allocation: 0 of 0 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 480 | 432 | 432 | 0 | 48 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A index | 160 | 144 | 144 | 0 | 16 | 0 |
| A subspan | 160 | 144 | 144 | 0 | 16 | 0 |
| A subtract | 160 | 144 | 144 | 0 | 16 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A block | 48 | 48 | 48 | 0 | 0 | 0 |
| A both-arms | 48 | 24 | 24 | 0 | 24 | 0 |
| A bound-in-the-arm | 48 | 48 | 48 | 0 | 0 | 0 |
| A loan | 48 | 48 | 48 | 0 | 0 | 0 |
| A match-arm | 48 | 48 | 48 | 0 | 0 | 0 |
| A one-arm | 48 | 48 | 48 | 0 | 0 | 0 |
| A other-arm | 48 | 48 | 48 | 0 | 0 | 0 |
| A other-arm-returns | 48 | 48 | 48 | 0 | 0 | 0 |
| A plain | 48 | 48 | 48 | 0 | 0 | 0 |
| A two-ifs | 48 | 24 | 24 | 0 | 24 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A defect:assert-in-arm | 120 | 108 | 108 | 0 | 12 | 0 |
| A defect:else | 120 | 108 | 108 | 0 | 12 | 0 |
| A defect:if | 120 | 108 | 108 | 0 | 12 | 0 |
| A defect:nested | 120 | 108 | 108 | 0 | 12 | 0 |
| A fact:asked | 240 | 192 | 192 | 0 | 48 | 0 |
| A fact:not-asked | 240 | 240 | 240 | 0 | 0 | 0 |
| A limit:known | 244 | 218 | 218 | 0 | 26 | 0 |
| A limit:read | 236 | 214 | 214 | 0 | 22 | 0 |
| A mix:down | 240 | 216 | 216 | 0 | 24 | 0 |
| A mix:kept | 240 | 216 | 216 | 0 | 24 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 432 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 16 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 16 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 16 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 160 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 160 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 160 |

crash, internal error or wrong result: 0
