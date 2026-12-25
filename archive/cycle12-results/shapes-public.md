| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 678 | 518 | 513 | 5 | 160 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a check before the break | 22 | 22 | 22 | 0 | 0 | 0 |
| L a check in the body | 19 | 19 | 19 | 0 | 0 | 0 |
| L a computed break | 23 | 12 | 12 | 0 | 11 | 0 |
| L a product as the result | 84 | 7 | 7 | 0 | 77 | 0 |
| L a return in the body | 77 | 74 | 71 | 3 | 3 | 0 |
| L break in a match arm | 92 | 83 | 82 | 1 | 9 | 0 |
| L one break | 83 | 76 | 76 | 0 | 7 | 0 |
| L the length is the state | 28 | 26 | 26 | 0 | 2 | 0 |
| L three continues | 26 | 25 | 24 | 1 | 1 | 0 |
| L two breaks | 92 | 86 | 86 | 0 | 6 | 0 |
| L two continues | 96 | 88 | 88 | 0 | 8 | 0 |
| L two states that swap | 36 | 0 | 0 | 0 | 36 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a field | 41 | 33 | 33 | 0 | 8 | 0 |
| L after an early return | 40 | 33 | 33 | 0 | 7 | 0 |
| L after another loop | 40 | 32 | 32 | 0 | 8 | 0 |
| L an argument | 41 | 33 | 33 | 0 | 8 | 0 |
| L an arm that rejoins twice | 33 | 18 | 18 | 0 | 15 | 0 |
| L before an early return | 41 | 33 | 33 | 0 | 8 | 0 |
| L before another loop | 42 | 24 | 23 | 1 | 18 | 0 |
| L block | 41 | 34 | 34 | 0 | 7 | 0 |
| L both arms | 41 | 18 | 15 | 3 | 23 | 0 |
| L bound in the arm | 34 | 29 | 29 | 0 | 5 | 0 |
| L loan | 34 | 25 | 25 | 0 | 9 | 0 |
| L match arm | 38 | 31 | 31 | 0 | 7 | 0 |
| L none arm | 35 | 30 | 30 | 0 | 5 | 0 |
| L one arm | 36 | 30 | 30 | 0 | 6 | 0 |
| L other arm | 34 | 28 | 28 | 0 | 6 | 0 |
| L plain | 41 | 35 | 34 | 1 | 6 | 0 |
| L through a local | 35 | 28 | 28 | 0 | 7 | 0 |
| L two ifs | 31 | 24 | 24 | 0 | 7 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L defect:asked later | 207 | 155 | 155 | 0 | 52 | 0 |
| L defect:changed after the check | 49 | 43 | 43 | 0 | 6 | 0 |
| L defect:no entry check | 42 | 32 | 31 | 1 | 10 | 0 |
| L defect:one way in only | 47 | 35 | 34 | 1 | 12 | 0 |
| L defect:spot in the loop | 292 | 217 | 216 | 1 | 75 | 0 |
| L defect:the length of another owner | 41 | 36 | 34 | 2 | 5 | 0 |
| L fact:(the defect) | 386 | 301 | 297 | 4 | 85 | 0 |
| L fact:a local | 62 | 41 | 41 | 0 | 21 | 0 |
| L fact:assert | 61 | 45 | 45 | 0 | 16 | 0 |
| L fact:if | 61 | 45 | 45 | 0 | 16 | 0 |
| L fact:joined | 53 | 42 | 41 | 1 | 11 | 0 |
| L fact:return | 55 | 44 | 44 | 0 | 11 | 0 |
| L limit:heap | 80 | 59 | 59 | 0 | 21 | 0 |
| L limit:part | 242 | 183 | 181 | 2 | 59 | 0 |
| L limit:span | 356 | 276 | 273 | 3 | 80 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 518 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 67 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 55 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 38 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 240 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 221 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 217 |

crash, internal error or wrong result: 0
