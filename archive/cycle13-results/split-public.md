exact values, no failed allocation: 32 of 32 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 32 | 32 | 32 | 0 | 0 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A Array<u16,3> | 4 | 4 | 4 | 0 | 0 | 0 |
| A D | 5 | 5 | 5 | 0 | 0 | 0 |
| A bool | 5 | 5 | 5 | 0 | 0 | 0 |
| A m16 | 4 | 4 | 4 | 0 | 0 | 0 |
| A u32 | 6 | 6 | 6 | 0 | 0 | 0 |
| A u8 | 4 | 4 | 4 | 0 | 0 | 0 |
| A usize | 4 | 4 | 4 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A overlap: the same range | 10 | 10 | 10 | 0 | 0 | 0 |
| A overlap: to the left | 12 | 12 | 12 | 0 | 0 | 0 |
| A overlap: to the right | 10 | 10 | 10 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A defect:wrong count | 6 | 6 | 6 | 0 | 0 | 0 |
| A defect:wrong first count | 15 | 15 | 15 | 0 | 0 | 0 |
| A defect:wrong no room | 11 | 11 | 11 | 0 | 0 | 0 |
| A limit:heap | 32 | 32 | 32 | 0 | 0 | 0 |
| A mix:Array<u16,3> | 4 | 4 | 4 | 0 | 0 | 0 |
| A mix:D | 5 | 5 | 5 | 0 | 0 | 0 |
| A mix:bool | 5 | 5 | 5 | 0 | 0 | 0 |
| A mix:m16 | 4 | 4 | 4 | 0 | 0 | 0 |
| A mix:u32 | 6 | 6 | 6 | 0 | 0 | 0 |
| A mix:u8 | 4 | 4 | 4 | 0 | 0 | 0 |
| A mix:usize | 4 | 4 | 4 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 32 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 21 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 11 |

crash, internal error or wrong result: 0
