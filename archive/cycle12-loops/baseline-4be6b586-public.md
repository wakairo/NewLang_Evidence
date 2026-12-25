| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 678 | 89 | 89 | 0 | 589 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a check before the break | 22 | 20 | 20 | 0 | 2 | 0 |
| L a check in the body | 19 | 18 | 18 | 0 | 1 | 0 |
| L a computed break | 23 | 0 | 0 | 0 | 23 | 0 |
| L a product as the result | 84 | 7 | 7 | 0 | 77 | 0 |
| L a return in the body | 77 | 7 | 7 | 0 | 70 | 0 |
| L break in a match arm | 92 | 8 | 8 | 0 | 84 | 0 |
| L one break | 83 | 9 | 9 | 0 | 74 | 0 |
| L the length is the state | 28 | 0 | 0 | 0 | 28 | 0 |
| L three continues | 26 | 0 | 0 | 0 | 26 | 0 |
| L two breaks | 92 | 11 | 11 | 0 | 81 | 0 |
| L two continues | 96 | 9 | 9 | 0 | 87 | 0 |
| L two states that swap | 36 | 0 | 0 | 0 | 36 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L a field | 41 | 5 | 5 | 0 | 36 | 0 |
| L after an early return | 40 | 7 | 7 | 0 | 33 | 0 |
| L after another loop | 40 | 6 | 6 | 0 | 34 | 0 |
| L an argument | 41 | 4 | 4 | 0 | 37 | 0 |
| L an arm that rejoins twice | 33 | 4 | 4 | 0 | 29 | 0 |
| L before an early return | 41 | 3 | 3 | 0 | 38 | 0 |
| L before another loop | 42 | 6 | 6 | 0 | 36 | 0 |
| L block | 41 | 5 | 5 | 0 | 36 | 0 |
| L both arms | 41 | 5 | 5 | 0 | 36 | 0 |
| L bound in the arm | 34 | 7 | 7 | 0 | 27 | 0 |
| L loan | 34 | 3 | 3 | 0 | 31 | 0 |
| L match arm | 38 | 5 | 5 | 0 | 33 | 0 |
| L none arm | 35 | 6 | 6 | 0 | 29 | 0 |
| L one arm | 36 | 6 | 6 | 0 | 30 | 0 |
| L other arm | 34 | 3 | 3 | 0 | 31 | 0 |
| L plain | 41 | 7 | 7 | 0 | 34 | 0 |
| L through a local | 35 | 2 | 2 | 0 | 33 | 0 |
| L two ifs | 31 | 5 | 5 | 0 | 26 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L defect:asked later | 207 | 51 | 51 | 0 | 156 | 0 |
| L defect:changed after the check | 49 | 0 | 0 | 0 | 49 | 0 |
| L defect:no entry check | 42 | 0 | 0 | 0 | 42 | 0 |
| L defect:one way in only | 47 | 0 | 0 | 0 | 47 | 0 |
| L defect:spot in the loop | 292 | 38 | 38 | 0 | 254 | 0 |
| L defect:the length of another owner | 41 | 0 | 0 | 0 | 41 | 0 |
| L fact:(the defect) | 386 | 51 | 51 | 0 | 335 | 0 |
| L fact:a local | 62 | 4 | 4 | 0 | 58 | 0 |
| L fact:assert | 61 | 11 | 11 | 0 | 50 | 0 |
| L fact:if | 61 | 8 | 8 | 0 | 53 | 0 |
| L fact:joined | 53 | 7 | 7 | 0 | 46 | 0 |
| L fact:return | 55 | 8 | 8 | 0 | 47 | 0 |
| L limit:heap | 80 | 12 | 12 | 0 | 68 | 0 |
| L limit:part | 242 | 35 | 35 | 0 | 207 | 0 |
| L limit:span | 356 | 42 | 42 | 0 | 314 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 213 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 194 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 182 |
| safe | NATIVE | ok |  | 89 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 240 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 221 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 217 |

crash, internal error or wrong result: 0
