| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 243 | 216 | 216 | 0 | 27 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A direct | 125 | 105 | 105 | 0 | 20 | 0 |
| A taken-apart | 118 | 111 | 111 | 0 | 7 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A difference | 37 | 29 | 29 | 0 | 8 | 0 |
| A difference-limit | 27 | 25 | 25 | 0 | 2 | 0 |
| A divide | 37 | 34 | 34 | 0 | 3 | 0 |
| A index | 35 | 33 | 33 | 0 | 2 | 0 |
| A index-field | 37 | 28 | 28 | 0 | 9 | 0 |
| A subspan | 35 | 32 | 32 | 0 | 3 | 0 |
| A sum | 35 | 35 | 35 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A fact:difference | 37 | 29 | 29 | 0 | 8 | 0 |
| A fact:difference-limit | 27 | 25 | 25 | 0 | 2 | 0 |
| A fact:divide | 37 | 34 | 34 | 0 | 3 | 0 |
| A fact:index | 35 | 33 | 33 | 0 | 2 | 0 |
| A fact:index-field | 37 | 28 | 28 | 0 | 9 | 0 |
| A fact:subspan | 35 | 32 | 32 | 0 | 3 | 0 |
| A fact:sum | 35 | 35 | 35 | 0 | 0 | 0 |
| A hazard:alias | 7 | 3 | 3 | 0 | 4 | 0 |
| A hazard:call | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:call-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:call-field | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:designator | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop-exit | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop-second | 14 | 10 | 10 | 0 | 4 | 0 |
| A hazard:match-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:one-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:other-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:replace | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:store | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:whole | 14 | 12 | 12 | 0 | 2 | 0 |
| A origin:call | 6 | 4 | 4 | 0 | 2 | 0 |
| A origin:if | 2 | 2 | 2 | 0 | 0 | 0 |
| A origin:if-both | 4 | 2 | 2 | 0 | 2 | 0 |
| A origin:kept | 4 | 2 | 2 | 0 | 2 | 0 |
| A origin:loop | 6 | 4 | 4 | 0 | 2 | 0 |
| A origin:made | 8 | 6 | 6 | 0 | 2 | 0 |
| A origin:match | 8 | 4 | 4 | 0 | 4 | 0 |
| A origin:option | 8 | 6 | 6 | 0 | 2 | 0 |
| A origin:two-lets | 8 | 7 | 7 | 0 | 1 | 0 |
| A spelling:direct | 125 | 105 | 105 | 0 | 20 | 0 |
| A spelling:taken-apart | 118 | 111 | 111 | 0 | 7 | 0 |
| A twin:other-field | 94 | 84 | 84 | 0 | 10 | 0 |
| A twin:value-taken-before | 95 | 95 | 95 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 216 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 11 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 10 |
| safe | CHECK | precision | USIZE-DIVISION-NONZERO | 3 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 3 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 72 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 64 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 37 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 35 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 35 |

crash, internal error or wrong result: 0
