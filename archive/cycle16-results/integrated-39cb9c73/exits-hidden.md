exact values, no failed allocation: 326 of 326 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W | 326 | 326 | 316 | 10 | 0 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W if, early | 32 | 32 | 32 | 0 | 0 | 0 |
| W if, helper | 32 | 32 | 32 | 0 | 0 | 0 |
| W if, return | 32 | 32 | 32 | 0 | 0 | 0 |
| W if, value | 32 | 32 | 32 | 0 | 0 | 0 |
| W loop, break | 38 | 38 | 28 | 10 | 0 | 0 |
| W loop, end break | 40 | 40 | 40 | 0 | 0 | 0 |
| W loop, flag | 39 | 39 | 39 | 0 | 0 | 0 |
| W loop, helper | 41 | 41 | 41 | 0 | 0 | 0 |
| W loop, return | 40 | 40 | 40 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W heap, owner | 18 | 18 | 18 | 0 | 0 | 0 |
| W int, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W int, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W int, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W int, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W int, ownref | 11 | 11 | 11 | 0 | 0 | 0 |
| W option, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W option, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W option, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W option, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W option, ownref | 11 | 11 | 11 | 0 | 0 | 0 |
| W osum, owner | 36 | 36 | 34 | 2 | 0 | 0 |
| W sum, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W sum, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W sum, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W sum, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W sum, ownref | 11 | 11 | 11 | 0 | 0 | 0 |
| W unit, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W unit, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W unit, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W unit, ownref | 12 | 12 | 12 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W both | 80 | 80 | 78 | 2 | 0 | 0 |
| W hit | 68 | 68 | 67 | 1 | 0 | 0 |
| W miss | 63 | 63 | 61 | 2 | 0 | 0 |
| W none | 33 | 33 | 32 | 1 | 0 | 0 |
| W round | 82 | 82 | 78 | 4 | 0 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W defect:owner lost at the hit | 45 | 45 | 40 | 5 | 0 | 0 |
| W defect:owner lost at the miss | 45 | 45 | 40 | 5 | 0 | 0 |
| W defect:released twice at the miss | 54 | 54 | 54 | 0 | 0 | 0 |
| W defect:released, then handed out | 18 | 18 | 18 | 0 | 0 | 0 |
| W defect:the first value, after the call | 108 | 108 | 108 | 0 | 0 | 0 |
| W defect:the first value, at the exit | 19 | 19 | 19 | 0 | 0 | 0 |
| W defect:the round before | 37 | 37 | 37 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 326 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 94 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 72 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 61 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 60 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 20 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 10 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 9 |

crash, internal error or wrong result: 0
