exact values, no failed allocation: 288 of 288 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W | 326 | 288 | 278 | 10 | 38 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W if, early | 32 | 32 | 32 | 0 | 0 | 0 |
| W if, helper | 32 | 28 | 28 | 0 | 4 | 0 |
| W if, return | 32 | 28 | 28 | 0 | 4 | 0 |
| W if, value | 32 | 27 | 27 | 0 | 5 | 0 |
| W loop, break | 40 | 40 | 30 | 10 | 0 | 0 |
| W loop, end break | 38 | 38 | 38 | 0 | 0 | 0 |
| W loop, flag | 40 | 34 | 34 | 0 | 6 | 0 |
| W loop, helper | 40 | 37 | 37 | 0 | 3 | 0 |
| W loop, return | 40 | 24 | 24 | 0 | 16 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W heap, owner | 18 | 16 | 16 | 0 | 2 | 0 |
| W int, cell | 12 | 12 | 12 | 0 | 0 | 0 |
| W int, field | 11 | 11 | 11 | 0 | 0 | 0 |
| W int, local | 9 | 9 | 9 | 0 | 0 | 0 |
| W int, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W int, ownref | 12 | 12 | 12 | 0 | 0 | 0 |
| W option, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W option, field | 12 | 8 | 8 | 0 | 4 | 0 |
| W option, local | 8 | 7 | 7 | 0 | 1 | 0 |
| W option, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W option, ownref | 12 | 8 | 8 | 0 | 4 | 0 |
| W osum, owner | 36 | 31 | 29 | 2 | 5 | 0 |
| W sum, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W sum, field | 12 | 8 | 8 | 0 | 4 | 0 |
| W sum, local | 8 | 6 | 6 | 0 | 2 | 0 |
| W sum, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W sum, ownref | 12 | 8 | 8 | 0 | 4 | 0 |
| W unit, cell | 11 | 11 | 11 | 0 | 0 | 0 |
| W unit, field | 12 | 12 | 12 | 0 | 0 | 0 |
| W unit, owner | 27 | 24 | 22 | 2 | 3 | 0 |
| W unit, ownref | 11 | 11 | 11 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W both | 78 | 71 | 70 | 1 | 7 | 0 |
| W hit | 67 | 58 | 54 | 4 | 9 | 0 |
| W miss | 84 | 68 | 65 | 3 | 16 | 0 |
| W none | 30 | 30 | 29 | 1 | 0 | 0 |
| W round | 67 | 61 | 60 | 1 | 6 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W defect:owner lost at the hit | 45 | 41 | 36 | 5 | 4 | 0 |
| W defect:owner lost at the miss | 45 | 39 | 34 | 5 | 6 | 0 |
| W defect:released twice at the miss | 54 | 48 | 48 | 0 | 6 | 0 |
| W defect:released, then handed out | 18 | 15 | 15 | 0 | 3 | 0 |
| W defect:the first value, after the call | 108 | 92 | 92 | 0 | 16 | 0 |
| W defect:the first value, at the exit | 18 | 15 | 15 | 0 | 3 | 0 |
| W defect:the round before | 38 | 38 | 38 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 288 |
| safe | CHECK | precision | P14-LOOP-PRECISION | 19 |
| safe | CHECK | precision | P6-JOIN-PRECISION | 19 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 87 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 72 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 60 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 51 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 20 |
| unsafe | CHECK | precision | P6-JOIN-PRECISION | 16 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 10 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 10 |

crash, internal error or wrong result: 0
