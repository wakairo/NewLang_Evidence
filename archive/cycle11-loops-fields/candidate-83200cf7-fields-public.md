| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 243 | 227 | 227 | 0 | 16 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A direct | 125 | 115 | 115 | 0 | 10 | 0 |
| A taken-apart | 118 | 112 | 112 | 0 | 6 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A difference | 37 | 31 | 31 | 0 | 6 | 0 |
| A difference-limit | 27 | 26 | 26 | 0 | 1 | 0 |
| A divide | 37 | 37 | 37 | 0 | 0 | 0 |
| A index | 35 | 34 | 34 | 0 | 1 | 0 |
| A index-field | 37 | 32 | 32 | 0 | 5 | 0 |
| A subspan | 35 | 32 | 32 | 0 | 3 | 0 |
| A sum | 35 | 35 | 35 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A fact:difference | 37 | 31 | 31 | 0 | 6 | 0 |
| A fact:difference-limit | 27 | 26 | 26 | 0 | 1 | 0 |
| A fact:divide | 37 | 37 | 37 | 0 | 0 | 0 |
| A fact:index | 35 | 34 | 34 | 0 | 1 | 0 |
| A fact:index-field | 37 | 32 | 32 | 0 | 5 | 0 |
| A fact:subspan | 35 | 32 | 32 | 0 | 3 | 0 |
| A fact:sum | 35 | 35 | 35 | 0 | 0 | 0 |
| A hazard:alias | 7 | 3 | 3 | 0 | 4 | 0 |
| A hazard:call | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:call-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:call-field | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:designator | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop-exit | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:loop-second | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:match-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:one-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:other-arm | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:replace | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:store | 14 | 14 | 14 | 0 | 0 | 0 |
| A hazard:whole | 14 | 14 | 14 | 0 | 0 | 0 |
| A origin:call | 6 | 4 | 4 | 0 | 2 | 0 |
| A origin:if | 2 | 2 | 2 | 0 | 0 | 0 |
| A origin:if-both | 4 | 2 | 2 | 0 | 2 | 0 |
| A origin:kept | 4 | 4 | 4 | 0 | 0 | 0 |
| A origin:loop | 6 | 4 | 4 | 0 | 2 | 0 |
| A origin:made | 8 | 8 | 8 | 0 | 0 | 0 |
| A origin:match | 8 | 4 | 4 | 0 | 4 | 0 |
| A origin:option | 8 | 6 | 6 | 0 | 2 | 0 |
| A origin:two-lets | 8 | 8 | 8 | 0 | 0 | 0 |
| A spelling:direct | 125 | 115 | 115 | 0 | 10 | 0 |
| A spelling:taken-apart | 118 | 112 | 112 | 0 | 6 | 0 |
| A twin:other-field | 94 | 90 | 90 | 0 | 4 | 0 |
| A twin:value-taken-before | 95 | 95 | 95 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 227 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 7 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 6 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 3 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 72 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 64 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 37 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 35 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 35 |

crash, internal error or wrong result: 0
