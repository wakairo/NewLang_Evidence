exact values, no failed allocation: 339 of 339 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 386 | 339 | 339 | 0 | 47 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E const both, fn elem | 4 | 4 | 4 | 0 | 0 | 0 |
| E const both, fn elem all | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, fn field | 3 | 2 | 2 | 0 | 1 | 0 |
| E const both, fn field replace | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, replace | 4 | 3 | 3 | 0 | 1 | 0 |
| E const both, store | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, whole | 4 | 4 | 4 | 0 | 0 | 0 |
| E const, fn elem | 18 | 16 | 16 | 0 | 2 | 0 |
| E const, fn elem all | 17 | 15 | 15 | 0 | 2 | 0 |
| E const, fn field | 18 | 15 | 15 | 0 | 3 | 0 |
| E const, fn field replace | 17 | 16 | 16 | 0 | 1 | 0 |
| E const, fn read | 5 | 5 | 5 | 0 | 0 | 0 |
| E const, replace | 20 | 19 | 19 | 0 | 1 | 0 |
| E const, store | 22 | 19 | 19 | 0 | 3 | 0 |
| E const, whole | 17 | 17 | 17 | 0 | 0 | 0 |
| E loop, fn elem | 13 | 13 | 13 | 0 | 0 | 0 |
| E loop, fn elem all | 13 | 10 | 10 | 0 | 3 | 0 |
| E loop, fn field | 12 | 10 | 10 | 0 | 2 | 0 |
| E loop, fn field replace | 14 | 12 | 12 | 0 | 2 | 0 |
| E loop, fn read | 3 | 3 | 3 | 0 | 0 | 0 |
| E loop, replace | 15 | 14 | 14 | 0 | 1 | 0 |
| E loop, store | 14 | 12 | 12 | 0 | 2 | 0 |
| E loop, whole | 13 | 13 | 13 | 0 | 0 | 0 |
| E param, fn elem | 18 | 15 | 15 | 0 | 3 | 0 |
| E param, fn elem all | 18 | 14 | 14 | 0 | 4 | 0 |
| E param, fn field | 17 | 14 | 14 | 0 | 3 | 0 |
| E param, fn field replace | 18 | 15 | 15 | 0 | 3 | 0 |
| E param, fn read | 4 | 4 | 4 | 0 | 0 | 0 |
| E param, replace | 20 | 17 | 17 | 0 | 3 | 0 |
| E param, store | 22 | 18 | 18 | 0 | 4 | 0 |
| E param, whole | 17 | 17 | 17 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E array ref, P | 31 | 26 | 26 | 0 | 5 | 0 |
| E array ref, W | 28 | 22 | 22 | 0 | 6 | 0 |
| E array ref, u32 | 11 | 11 | 11 | 0 | 0 | 0 |
| E entry, u32 | 36 | 36 | 36 | 0 | 0 | 0 |
| E heap span, P | 26 | 20 | 20 | 0 | 6 | 0 |
| E heap span, W | 32 | 28 | 28 | 0 | 4 | 0 |
| E heap span, u32 | 12 | 12 | 12 | 0 | 0 | 0 |
| E heap, P | 29 | 20 | 20 | 0 | 9 | 0 |
| E heap, W | 27 | 22 | 22 | 0 | 5 | 0 |
| E heap, u32 | 14 | 14 | 14 | 0 | 0 | 0 |
| E local, P | 32 | 31 | 31 | 0 | 1 | 0 |
| E local, W | 25 | 24 | 24 | 0 | 1 | 0 |
| E local, u32 | 13 | 13 | 13 | 0 | 0 | 0 |
| E span, P | 26 | 22 | 22 | 0 | 4 | 0 |
| E span, W | 30 | 24 | 24 | 0 | 6 | 0 |
| E span, u32 | 14 | 14 | 14 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E none | 68 | 68 | 68 | 0 | 0 | 0 |
| E old copy | 35 | 35 | 35 | 0 | 0 | 0 |
| E other field | 51 | 9 | 9 | 0 | 42 | 0 |
| E same element | 130 | 125 | 125 | 0 | 5 | 0 |
| E same field | 102 | 102 | 102 | 0 | 0 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E defect:the guard of the index is too weak | 248 | 206 | 206 | 0 | 42 | 0 |
| E defect:the number before the write | 138 | 133 | 133 | 0 | 5 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 339 |
| safe | CHECK | precision | USIZE-DIVISION-NONZERO | 42 |
| safe | CHECK | host | P3-RESOURCE-LIMIT | 5 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 238 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 134 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 14 |

crash, internal error or wrong result: 0
