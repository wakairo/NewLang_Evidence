exact values, no failed allocation: 74 of 74 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 386 | 74 | 74 | 0 | 312 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E const both, fn elem | 4 | 0 | 0 | 0 | 4 | 0 |
| E const both, fn elem all | 2 | 0 | 0 | 0 | 2 | 0 |
| E const both, fn field | 3 | 0 | 0 | 0 | 3 | 0 |
| E const both, fn field replace | 2 | 0 | 0 | 0 | 2 | 0 |
| E const both, replace | 4 | 2 | 2 | 0 | 2 | 0 |
| E const both, store | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, whole | 4 | 3 | 3 | 0 | 1 | 0 |
| E const, fn elem | 18 | 1 | 1 | 0 | 17 | 0 |
| E const, fn elem all | 17 | 0 | 0 | 0 | 17 | 0 |
| E const, fn field | 18 | 0 | 0 | 0 | 18 | 0 |
| E const, fn field replace | 17 | 0 | 0 | 0 | 17 | 0 |
| E const, fn read | 5 | 1 | 1 | 0 | 4 | 0 |
| E const, replace | 20 | 9 | 9 | 0 | 11 | 0 |
| E const, store | 22 | 10 | 10 | 0 | 12 | 0 |
| E const, whole | 17 | 7 | 7 | 0 | 10 | 0 |
| E loop, fn elem | 13 | 0 | 0 | 0 | 13 | 0 |
| E loop, fn elem all | 13 | 0 | 0 | 0 | 13 | 0 |
| E loop, fn field | 12 | 0 | 0 | 0 | 12 | 0 |
| E loop, fn field replace | 14 | 0 | 0 | 0 | 14 | 0 |
| E loop, fn read | 3 | 0 | 0 | 0 | 3 | 0 |
| E loop, replace | 15 | 6 | 6 | 0 | 9 | 0 |
| E loop, store | 14 | 4 | 4 | 0 | 10 | 0 |
| E loop, whole | 13 | 6 | 6 | 0 | 7 | 0 |
| E param, fn elem | 18 | 0 | 0 | 0 | 18 | 0 |
| E param, fn elem all | 18 | 0 | 0 | 0 | 18 | 0 |
| E param, fn field | 17 | 0 | 0 | 0 | 17 | 0 |
| E param, fn field replace | 18 | 0 | 0 | 0 | 18 | 0 |
| E param, fn read | 4 | 0 | 0 | 0 | 4 | 0 |
| E param, replace | 20 | 8 | 8 | 0 | 12 | 0 |
| E param, store | 22 | 7 | 7 | 0 | 15 | 0 |
| E param, whole | 17 | 9 | 9 | 0 | 8 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E array ref, P | 31 | 0 | 0 | 0 | 31 | 0 |
| E array ref, W | 28 | 0 | 0 | 0 | 28 | 0 |
| E array ref, u32 | 11 | 9 | 9 | 0 | 2 | 0 |
| E entry, u32 | 36 | 25 | 25 | 0 | 11 | 0 |
| E heap span, P | 26 | 0 | 0 | 0 | 26 | 0 |
| E heap span, W | 32 | 0 | 0 | 0 | 32 | 0 |
| E heap span, u32 | 12 | 11 | 11 | 0 | 1 | 0 |
| E heap, P | 29 | 0 | 0 | 0 | 29 | 0 |
| E heap, W | 27 | 0 | 0 | 0 | 27 | 0 |
| E heap, u32 | 14 | 10 | 10 | 0 | 4 | 0 |
| E local, P | 32 | 0 | 0 | 0 | 32 | 0 |
| E local, W | 25 | 0 | 0 | 0 | 25 | 0 |
| E local, u32 | 13 | 11 | 11 | 0 | 2 | 0 |
| E span, P | 26 | 0 | 0 | 0 | 26 | 0 |
| E span, W | 30 | 0 | 0 | 0 | 30 | 0 |
| E span, u32 | 14 | 8 | 8 | 0 | 6 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E none | 68 | 14 | 14 | 0 | 54 | 0 |
| E old copy | 35 | 13 | 13 | 0 | 22 | 0 |
| E other field | 51 | 0 | 0 | 0 | 51 | 0 |
| E same element | 130 | 19 | 19 | 0 | 111 | 0 |
| E same field | 102 | 28 | 28 | 0 | 74 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E defect:the guard of the index is too weak | 248 | 42 | 42 | 0 | 206 | 0 |
| E defect:the number before the write | 138 | 32 | 32 | 0 | 106 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 289 |
| safe | NATIVE | ok |  | 74 |
| safe | CHECK | unsupported | HEAP-LINK-ROOT-PROFILE | 23 |
| unsafe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 213 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 118 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 28 |
| unsafe | CHECK | unsupported | HEAP-LINK-ROOT-PROFILE | 23 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 4 |

crash, internal error or wrong result: 0
