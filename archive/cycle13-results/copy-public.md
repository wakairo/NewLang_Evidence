exact values, no failed allocation: 142 of 142 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 174 | 142 | 142 | 0 | 32 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A Array<u16,3> | 16 | 12 | 12 | 0 | 4 | 0 |
| A D | 26 | 21 | 21 | 0 | 5 | 0 |
| A bool | 13 | 8 | 8 | 0 | 5 | 0 |
| A divisor | 12 | 12 | 12 | 0 | 0 | 0 |
| A index | 12 | 12 | 12 | 0 | 0 | 0 |
| A m16 | 15 | 11 | 11 | 0 | 4 | 0 |
| A subspan | 12 | 12 | 12 | 0 | 0 | 0 |
| A subtraction | 12 | 12 | 12 | 0 | 0 | 0 |
| A u32 | 14 | 8 | 8 | 0 | 6 | 0 |
| A u8 | 23 | 19 | 19 | 0 | 4 | 0 |
| A usize | 19 | 15 | 15 | 0 | 4 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A facts: copy | 8 | 8 | 8 | 0 | 0 | 0 |
| A facts: copy a part | 8 | 8 | 8 | 0 | 0 | 0 |
| A facts: copy in a function | 8 | 8 | 8 | 0 | 0 | 0 |
| A facts: copy in a loop | 8 | 8 | 8 | 0 | 0 | 0 |
| A facts: copy in an arm | 8 | 8 | 8 | 0 | 0 | 0 |
| A facts: copy to the other name | 8 | 8 | 8 | 0 | 0 | 0 |
| A lengths: both cut by k | 7 | 7 | 7 | 0 | 0 | 0 |
| A lengths: equal lengths | 14 | 14 | 14 | 0 | 0 | 0 |
| A lengths: equal, return | 8 | 8 | 8 | 0 | 0 | 0 |
| A lengths: the rest | 8 | 8 | 8 | 0 | 0 | 0 |
| A lengths: the same n | 8 | 8 | 8 | 0 | 0 | 0 |
| A lengths: the shorter one | 11 | 11 | 11 | 0 | 0 | 0 |
| A lengths: two lets | 3 | 3 | 3 | 0 | 0 | 0 |
| A overlap: the same range | 21 | 11 | 11 | 0 | 10 | 0 |
| A overlap: to the left | 21 | 9 | 9 | 0 | 12 | 0 |
| A overlap: to the right | 21 | 11 | 11 | 0 | 10 | 0 |
| A owners and modes | 4 | 4 | 4 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A defect:arrays of different lengths | 1 | 1 | 1 | 0 | 0 | 0 |
| A defect:at least | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:at most | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:first whole | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:no check | 7 | 7 | 7 | 0 | 0 | 0 |
| A defect:no cut | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:not equal | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:not released | 1 | 1 | 1 | 0 | 0 | 0 |
| A defect:one bound | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:one short | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:one way in | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:other arm | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:other count | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other let | 3 | 3 | 3 | 0 | 0 | 0 |
| A defect:other start | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:released in the loan | 1 | 1 | 1 | 0 | 0 | 0 |
| A defect:second whole | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:stale divisor | 12 | 12 | 12 | 0 | 0 | 0 |
| A defect:stale index | 12 | 12 | 12 | 0 | 0 | 0 |
| A defect:stale subspan | 12 | 12 | 12 | 0 | 0 | 0 |
| A defect:stale subtraction | 12 | 12 | 12 | 0 | 0 | 0 |
| A defect:the longer one | 4 | 4 | 4 | 0 | 0 | 0 |
| A defect:two buffers | 1 | 1 | 1 | 0 | 0 | 0 |
| A defect:wrong count | 21 | 15 | 15 | 0 | 6 | 0 |
| A defect:wrong first count | 21 | 6 | 6 | 0 | 15 | 0 |
| A defect:wrong no room | 21 | 10 | 10 | 0 | 11 | 0 |
| A fact:again | 28 | 28 | 28 | 0 | 0 | 0 |
| A fact:bound | 20 | 20 | 20 | 0 | 0 | 0 |
| A limit:- | 4 | 4 | 4 | 0 | 0 | 0 |
| A limit:array | 63 | 63 | 63 | 0 | 0 | 0 |
| A limit:element | 24 | 24 | 24 | 0 | 0 | 0 |
| A limit:heap | 59 | 27 | 27 | 0 | 32 | 0 |
| A limit:last | 24 | 24 | 24 | 0 | 0 | 0 |
| A mix:Array<u16,3> | 16 | 12 | 12 | 0 | 4 | 0 |
| A mix:D | 26 | 21 | 21 | 0 | 5 | 0 |
| A mix:bool | 13 | 8 | 8 | 0 | 5 | 0 |
| A mix:m16 | 15 | 11 | 11 | 0 | 4 | 0 |
| A mix:u32 | 14 | 8 | 8 | 0 | 6 | 0 |
| A mix:u8 | 23 | 19 | 19 | 0 | 4 | 0 |
| A mix:usize | 19 | 15 | 15 | 0 | 4 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 142 |
| safe | CHECK | host | P3-RESOURCE-LIMIT | 32 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 95 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 41 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 12 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 12 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 12 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 1 |
| unsafe | CHECK | semantic | P3-REF-CONFLICT | 1 |

crash, internal error or wrong result: 0
