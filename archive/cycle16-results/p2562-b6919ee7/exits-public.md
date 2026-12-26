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
| W loop, break | 40 | 40 | 30 | 10 | 0 | 0 |
| W loop, end break | 38 | 38 | 38 | 0 | 0 | 0 |
| W loop, flag | 40 | 40 | 40 | 0 | 0 | 0 |
| W loop, helper | 40 | 40 | 40 | 0 | 0 | 0 |
| W loop, return | 40 | 40 | 40 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W heap, owner | 18 | 18 | 18 | 0 | 0 | 0 |
| W int, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W int, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W int, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W int, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W int, ownref | 12 | 12 | 12 | 0 | 0 | 0 |
| W option, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W option, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W option, local | 8 | 8 | 8 | 0 | 0 | 0 |
| W option, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W option, ownref | 12 | 12 | 12 | 0 | 0 | 0 |
| W osum, owner | 36 | 36 | 34 | 2 | 0 | 0 |
| W sum, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W sum, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W sum, local | 8 | 8 | 8 | 0 | 0 | 0 |
| W sum, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W sum, ownref | 12 | 12 | 12 | 0 | 0 | 0 |
| W unit, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W unit, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W unit, owner | 27 | 27 | 25 | 2 | 0 | 0 |
| W unit, ownref | 11 | 11 | 11 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W both | 78 | 78 | 77 | 1 | 0 | 0 |
| W hit | 67 | 67 | 63 | 4 | 0 | 0 |
| W miss | 84 | 84 | 81 | 3 | 0 | 0 |
| W none | 30 | 30 | 29 | 1 | 0 | 0 |
| W round | 67 | 67 | 66 | 1 | 0 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W defect:owner lost at the hit | 45 | 45 | 40 | 5 | 0 | 0 |
| W defect:owner lost at the miss | 45 | 45 | 40 | 5 | 0 | 0 |
| W defect:released twice at the miss | 54 | 54 | 54 | 0 | 0 | 0 |
| W defect:released, then handed out | 18 | 18 | 18 | 0 | 0 | 0 |
| W defect:the first value, after the call | 108 | 108 | 108 | 0 | 0 | 0 |
| W defect:the first value, at the exit | 18 | 18 | 18 | 0 | 0 | 0 |
| W defect:the round before | 38 | 38 | 38 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 326 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 96 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 72 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 60 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 58 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 20 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 10 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 10 |

crash, internal error or wrong result: 0
