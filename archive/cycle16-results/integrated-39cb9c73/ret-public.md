exact values, no failed allocation: 510 of 510 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 510 | 510 | 485 | 25 | 0 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R break | 180 | 180 | 155 | 25 | 0 | 0 |
| R flag | 126 | 126 | 126 | 0 | 0 | 0 |
| R return | 204 | 204 | 204 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R heap inside | 39 | 39 | 34 | 5 | 0 | 0 |
| R heap outside | 64 | 64 | 64 | 0 | 0 | 0 |
| R int none | 37 | 37 | 37 | 0 | 0 | 0 |
| R intsum none | 37 | 37 | 37 | 0 | 0 | 0 |
| R option inside | 39 | 39 | 39 | 0 | 0 | 0 |
| R option outside | 109 | 109 | 99 | 10 | 0 | 0 |
| R plain none | 37 | 37 | 37 | 0 | 0 | 0 |
| R sum inside | 39 | 39 | 39 | 0 | 0 | 0 |
| R sum outside | 109 | 109 | 99 | 10 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R deep | 171 | 171 | 159 | 12 | 0 | 0 |
| R if | 295 | 295 | 284 | 11 | 0 | 0 |
| R match | 44 | 44 | 42 | 2 | 0 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R defect:kept by the round | 30 | 30 | 30 | 0 | 0 | 0 |
| R defect:moved, then the next round | 30 | 30 | 30 | 0 | 0 | 0 |
| R defect:other owner lost at the end | 108 | 108 | 108 | 0 | 0 | 0 |
| R defect:other owner lost on the exit edge | 69 | 69 | 69 | 0 | 0 | 0 |
| R defect:owner lost at the end | 30 | 30 | 20 | 10 | 0 | 0 |
| R defect:owner lost on the exit edge | 50 | 50 | 40 | 10 | 0 | 0 |
| R defect:released twice at the end | 30 | 30 | 30 | 0 | 0 | 0 |
| R defect:returned after it was released | 75 | 75 | 75 | 0 | 0 | 0 |
| R defect:the guard is too weak | 63 | 63 | 63 | 0 | 0 | 0 |
| R defect:the other one is lost | 10 | 10 | 5 | 5 | 0 | 0 |
| R defect:used after it went out | 15 | 15 | 15 | 0 | 0 | 0 |
| R fact:count | 256 | 256 | 241 | 15 | 0 | 0 |
| R fact:divide | 77 | 77 | 76 | 1 | 0 | 0 |
| R fact:index | 53 | 53 | 53 | 0 | 0 | 0 |
| R fact:scan | 124 | 124 | 115 | 9 | 0 | 0 |
| R mix:alone | 176 | 176 | 164 | 12 | 0 | 0 |
| R mix:another owner | 334 | 334 | 321 | 13 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 510 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 172 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 130 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 120 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 32 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 31 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 25 |

crash, internal error or wrong result: 0
