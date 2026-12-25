| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 480 | 240 | 240 | 0 | 240 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A index | 160 | 80 | 80 | 0 | 80 | 0 |
| A subspan | 160 | 80 | 80 | 0 | 80 | 0 |
| A subtract | 160 | 80 | 80 | 0 | 80 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A block | 48 | 24 | 24 | 0 | 24 | 0 |
| A both-arms | 48 | 24 | 24 | 0 | 24 | 0 |
| A bound-in-the-arm | 48 | 24 | 24 | 0 | 24 | 0 |
| A loan | 48 | 24 | 24 | 0 | 24 | 0 |
| A match-arm | 48 | 24 | 24 | 0 | 24 | 0 |
| A one-arm | 48 | 24 | 24 | 0 | 24 | 0 |
| A other-arm | 48 | 24 | 24 | 0 | 24 | 0 |
| A other-arm-returns | 48 | 24 | 24 | 0 | 24 | 0 |
| A plain | 48 | 24 | 24 | 0 | 24 | 0 |
| A two-ifs | 48 | 24 | 24 | 0 | 24 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A defect:assert-in-arm | 120 | 60 | 60 | 0 | 60 | 0 |
| A defect:else | 120 | 60 | 60 | 0 | 60 | 0 |
| A defect:if | 120 | 60 | 60 | 0 | 60 | 0 |
| A defect:nested | 120 | 60 | 60 | 0 | 60 | 0 |
| A fact:asked | 240 | 0 | 0 | 0 | 240 | 0 |
| A fact:not-asked | 240 | 240 | 240 | 0 | 0 | 0 |
| A limit:known | 244 | 109 | 109 | 0 | 135 | 0 |
| A limit:read | 236 | 131 | 131 | 0 | 105 | 0 |
| A mix:down | 240 | 120 | 120 | 0 | 120 | 0 |
| A mix:kept | 240 | 120 | 120 | 0 | 120 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 240 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 80 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 80 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 80 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 160 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 160 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 160 |

crash, internal error or wrong result: 0
