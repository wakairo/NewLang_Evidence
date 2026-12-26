exact values, no failed allocation: 574 of 574 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 678 | 574 | 569 | 5 | 104 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a check before the break | 22 | 22 | 22 | 0 | 0 | 0 |
| L a check in the body | 19 | 19 | 19 | 0 | 0 | 0 |
| L a computed break | 23 | 22 | 22 | 0 | 1 | 0 |
| L a product as the result | 84 | 7 | 7 | 0 | 77 | 0 |
| L a return in the body | 77 | 74 | 71 | 3 | 3 | 0 |
| L break in a match arm | 92 | 87 | 86 | 1 | 5 | 0 |
| L one break | 83 | 78 | 78 | 0 | 5 | 0 |
| L the length is the state | 28 | 27 | 27 | 0 | 1 | 0 |
| L three continues | 26 | 26 | 25 | 1 | 0 | 0 |
| L two breaks | 92 | 88 | 88 | 0 | 4 | 0 |
| L two continues | 96 | 90 | 90 | 0 | 6 | 0 |
| L two states that swap | 36 | 34 | 34 | 0 | 2 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a field | 41 | 35 | 35 | 0 | 6 | 0 |
| L after an early return | 40 | 36 | 36 | 0 | 4 | 0 |
| L after another loop | 40 | 35 | 35 | 0 | 5 | 0 |
| L an argument | 41 | 36 | 36 | 0 | 5 | 0 |
| L an arm that rejoins twice | 33 | 21 | 21 | 0 | 12 | 0 |
| L before an early return | 41 | 36 | 36 | 0 | 5 | 0 |
| L before another loop | 42 | 39 | 38 | 1 | 3 | 0 |
| L block | 41 | 36 | 36 | 0 | 5 | 0 |
| L both arms | 41 | 18 | 15 | 3 | 23 | 0 |
| L bound in the arm | 34 | 31 | 31 | 0 | 3 | 0 |
| L loan | 34 | 29 | 29 | 0 | 5 | 0 |
| L match arm | 38 | 34 | 34 | 0 | 4 | 0 |
| L none arm | 35 | 32 | 32 | 0 | 3 | 0 |
| L one arm | 36 | 33 | 33 | 0 | 3 | 0 |
| L other arm | 34 | 29 | 29 | 0 | 5 | 0 |
| L plain | 41 | 37 | 36 | 1 | 4 | 0 |
| L through a local | 35 | 31 | 31 | 0 | 4 | 0 |
| L two ifs | 31 | 26 | 26 | 0 | 5 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L defect:asked later | 207 | 159 | 159 | 0 | 48 | 0 |
| L defect:changed after the check | 49 | 43 | 43 | 0 | 6 | 0 |
| L defect:no entry check | 42 | 32 | 31 | 1 | 10 | 0 |
| L defect:one way in only | 47 | 37 | 36 | 1 | 10 | 0 |
| L defect:spot in the loop | 292 | 266 | 265 | 1 | 26 | 0 |
| L defect:the length of another owner | 41 | 37 | 35 | 2 | 4 | 0 |
| L fact:(the defect) | 386 | 308 | 304 | 4 | 78 | 0 |
| L fact:a local | 62 | 53 | 53 | 0 | 9 | 0 |
| L fact:assert | 61 | 56 | 56 | 0 | 5 | 0 |
| L fact:if | 61 | 54 | 54 | 0 | 7 | 0 |
| L fact:joined | 53 | 51 | 50 | 1 | 2 | 0 |
| L fact:return | 55 | 52 | 52 | 0 | 3 | 0 |
| L limit:heap | 80 | 66 | 66 | 0 | 14 | 0 |
| L limit:part | 242 | 205 | 203 | 2 | 37 | 0 |
| L limit:span | 356 | 303 | 300 | 3 | 53 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 574 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 41 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 35 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 28 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 240 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 221 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 217 |

crash, internal error or wrong result: 0
