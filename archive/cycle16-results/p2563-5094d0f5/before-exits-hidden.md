exact values, no failed allocation: 291 of 291 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W | 326 | 291 | 281 | 10 | 35 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W if, early | 32 | 32 | 32 | 0 | 0 | 0 |
| W if, helper | 32 | 28 | 28 | 0 | 4 | 0 |
| W if, return | 32 | 28 | 28 | 0 | 4 | 0 |
| W if, value | 32 | 27 | 27 | 0 | 5 | 0 |
| W loop, break | 38 | 38 | 28 | 10 | 0 | 0 |
| W loop, end break | 40 | 40 | 40 | 0 | 0 | 0 |
| W loop, flag | 39 | 36 | 36 | 0 | 3 | 0 |
| W loop, helper | 41 | 35 | 35 | 0 | 6 | 0 |
| W loop, return | 40 | 27 | 27 | 0 | 13 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W heap, owner | 18 | 15 | 15 | 0 | 3 | 0 |
| W int, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W int, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W int, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W int, owner | 27 | 25 | 23 | 2 | 2 | 0 |
| W int, ownref | 11 | 11 | 11 | 0 | 0 | 0 |
| W option, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W option, field | 11 | 8 | 8 | 0 | 3 | 0 |
| W option, local | 9 | 8 | 8 | 0 | 1 | 0 |
| W option, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W option, ownref | 11 | 7 | 7 | 0 | 4 | 0 |
| W osum, owner | 36 | 32 | 30 | 2 | 4 | 0 |
| W sum, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W sum, field | 11 | 7 | 7 | 0 | 4 | 0 |
| W sum, local | 9 | 8 | 8 | 0 | 1 | 0 |
| W sum, owner | 27 | 23 | 21 | 2 | 4 | 0 |
| W sum, ownref | 11 | 8 | 8 | 0 | 3 | 0 |
| W unit, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W unit, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W unit, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W unit, ownref | 12 | 12 | 12 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W both | 80 | 67 | 65 | 2 | 13 | 0 |
| W hit | 68 | 62 | 61 | 1 | 6 | 0 |
| W miss | 63 | 56 | 54 | 2 | 7 | 0 |
| W none | 33 | 33 | 32 | 1 | 0 | 0 |
| W round | 82 | 73 | 69 | 4 | 9 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W defect:owner lost at the hit | 45 | 39 | 34 | 5 | 6 | 0 |
| W defect:owner lost at the miss | 45 | 40 | 35 | 5 | 5 | 0 |
| W defect:released twice at the miss | 54 | 48 | 48 | 0 | 6 | 0 |
| W defect:released, then handed out | 18 | 16 | 16 | 0 | 2 | 0 |
| W defect:the first value, after the call | 108 | 94 | 94 | 0 | 14 | 0 |
| W defect:the first value, at the exit | 19 | 17 | 17 | 0 | 2 | 0 |
| W defect:the round before | 37 | 37 | 37 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 291 |
| safe | CHECK | precision | P14-LOOP-PRECISION | 19 |
| safe | CHECK | precision | P6-JOIN-PRECISION | 16 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 85 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 72 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 60 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 56 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 20 |
| unsafe | CHECK | precision | P6-JOIN-PRECISION | 14 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 10 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 9 |

crash, internal error or wrong result: 0
