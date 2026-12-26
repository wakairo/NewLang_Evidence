exact values, no failed allocation: 346 of 346 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 385 | 346 | 346 | 0 | 39 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E const both, fn elem | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, fn elem all | 3 | 2 | 2 | 0 | 1 | 0 |
| E const both, fn field | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, fn field replace | 3 | 2 | 2 | 0 | 1 | 0 |
| E const both, replace | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, store | 4 | 4 | 4 | 0 | 0 | 0 |
| E const both, whole | 2 | 2 | 2 | 0 | 0 | 0 |
| E const, fn elem | 23 | 21 | 21 | 0 | 2 | 0 |
| E const, fn elem all | 18 | 16 | 16 | 0 | 2 | 0 |
| E const, fn field | 17 | 16 | 16 | 0 | 1 | 0 |
| E const, fn field replace | 18 | 15 | 15 | 0 | 3 | 0 |
| E const, fn read | 1 | 1 | 1 | 0 | 0 | 0 |
| E const, replace | 21 | 18 | 18 | 0 | 3 | 0 |
| E const, store | 19 | 18 | 18 | 0 | 1 | 0 |
| E const, whole | 19 | 19 | 19 | 0 | 0 | 0 |
| E loop, fn elem | 16 | 11 | 11 | 0 | 5 | 0 |
| E loop, fn elem all | 12 | 10 | 10 | 0 | 2 | 0 |
| E loop, fn field | 13 | 11 | 11 | 0 | 2 | 0 |
| E loop, fn field replace | 11 | 9 | 9 | 0 | 2 | 0 |
| E loop, fn read | 3 | 3 | 3 | 0 | 0 | 0 |
| E loop, replace | 14 | 11 | 11 | 0 | 3 | 0 |
| E loop, store | 15 | 13 | 13 | 0 | 2 | 0 |
| E loop, whole | 11 | 11 | 11 | 0 | 0 | 0 |
| E param, fn elem | 23 | 21 | 21 | 0 | 2 | 0 |
| E param, fn elem all | 17 | 16 | 16 | 0 | 1 | 0 |
| E param, fn field | 18 | 17 | 17 | 0 | 1 | 0 |
| E param, fn field replace | 17 | 16 | 16 | 0 | 1 | 0 |
| E param, fn read | 2 | 2 | 2 | 0 | 0 | 0 |
| E param, replace | 21 | 20 | 20 | 0 | 1 | 0 |
| E param, store | 19 | 19 | 19 | 0 | 0 | 0 |
| E param, whole | 19 | 19 | 19 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E array ref, P | 30 | 27 | 27 | 0 | 3 | 0 |
| E array ref, W | 29 | 25 | 25 | 0 | 4 | 0 |
| E array ref, u32 | 11 | 11 | 11 | 0 | 0 | 0 |
| E entry, u32 | 35 | 35 | 35 | 0 | 0 | 0 |
| E heap span, P | 26 | 18 | 18 | 0 | 8 | 0 |
| E heap span, W | 33 | 27 | 27 | 0 | 6 | 0 |
| E heap span, u32 | 11 | 11 | 11 | 0 | 0 | 0 |
| E heap, P | 29 | 23 | 23 | 0 | 6 | 0 |
| E heap, W | 28 | 26 | 26 | 0 | 2 | 0 |
| E heap, u32 | 13 | 13 | 13 | 0 | 0 | 0 |
| E local, P | 32 | 32 | 32 | 0 | 0 | 0 |
| E local, W | 26 | 24 | 24 | 0 | 2 | 0 |
| E local, u32 | 12 | 12 | 12 | 0 | 0 | 0 |
| E span, P | 27 | 24 | 24 | 0 | 3 | 0 |
| E span, W | 30 | 25 | 25 | 0 | 5 | 0 |
| E span, u32 | 13 | 13 | 13 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E none | 67 | 67 | 67 | 0 | 0 | 0 |
| E old copy | 43 | 43 | 43 | 0 | 0 | 0 |
| E other field | 39 | 5 | 5 | 0 | 34 | 0 |
| E same element | 143 | 138 | 138 | 0 | 5 | 0 |
| E same field | 93 | 93 | 93 | 0 | 0 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E defect:the guard of the index is too weak | 250 | 216 | 216 | 0 | 34 | 0 |
| E defect:the number before the write | 135 | 130 | 130 | 0 | 5 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 346 |
| safe | CHECK | precision | USIZE-DIVISION-NONZERO | 34 |
| safe | CHECK | host | P3-RESOURCE-LIMIT | 5 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 234 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 137 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 14 |

crash, internal error or wrong result: 0
