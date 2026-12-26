exact values, no failed allocation: 510 of 510 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 510 | 510 | 485 | 25 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 510 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 170 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 132 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 120 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 40 |
| unsafe | CHECK | semantic | P14-BREAK-AVAILABILITY | 25 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 23 |

crash, internal error or wrong result: 0
