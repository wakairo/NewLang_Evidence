exact values, no failed allocation: 69 of 69 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 385 | 69 | 69 | 0 | 316 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E const both, fn elem | 2 | 0 | 0 | 0 | 2 | 0 |
| E const both, fn elem all | 3 | 0 | 0 | 0 | 3 | 0 |
| E const both, fn field | 2 | 0 | 0 | 0 | 2 | 0 |
| E const both, fn field replace | 3 | 0 | 0 | 0 | 3 | 0 |
| E const both, replace | 2 | 1 | 1 | 0 | 1 | 0 |
| E const both, store | 4 | 4 | 4 | 0 | 0 | 0 |
| E const both, whole | 2 | 1 | 1 | 0 | 1 | 0 |
| E const, fn elem | 23 | 2 | 2 | 0 | 21 | 0 |
| E const, fn elem all | 18 | 0 | 0 | 0 | 18 | 0 |
| E const, fn field | 17 | 0 | 0 | 0 | 17 | 0 |
| E const, fn field replace | 18 | 0 | 0 | 0 | 18 | 0 |
| E const, fn read | 1 | 0 | 0 | 0 | 1 | 0 |
| E const, replace | 21 | 10 | 10 | 0 | 11 | 0 |
| E const, store | 19 | 9 | 9 | 0 | 10 | 0 |
| E const, whole | 19 | 6 | 6 | 0 | 13 | 0 |
| E loop, fn elem | 16 | 0 | 0 | 0 | 16 | 0 |
| E loop, fn elem all | 12 | 0 | 0 | 0 | 12 | 0 |
| E loop, fn field | 13 | 0 | 0 | 0 | 13 | 0 |
| E loop, fn field replace | 11 | 0 | 0 | 0 | 11 | 0 |
| E loop, fn read | 3 | 0 | 0 | 0 | 3 | 0 |
| E loop, replace | 14 | 4 | 4 | 0 | 10 | 0 |
| E loop, store | 15 | 5 | 5 | 0 | 10 | 0 |
| E loop, whole | 11 | 4 | 4 | 0 | 7 | 0 |
| E param, fn elem | 23 | 0 | 0 | 0 | 23 | 0 |
| E param, fn elem all | 17 | 0 | 0 | 0 | 17 | 0 |
| E param, fn field | 18 | 0 | 0 | 0 | 18 | 0 |
| E param, fn field replace | 17 | 0 | 0 | 0 | 17 | 0 |
| E param, fn read | 2 | 0 | 0 | 0 | 2 | 0 |
| E param, replace | 21 | 9 | 9 | 0 | 12 | 0 |
| E param, store | 19 | 7 | 7 | 0 | 12 | 0 |
| E param, whole | 19 | 7 | 7 | 0 | 12 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E array ref, P | 30 | 0 | 0 | 0 | 30 | 0 |
| E array ref, W | 29 | 0 | 0 | 0 | 29 | 0 |
| E array ref, u32 | 11 | 8 | 8 | 0 | 3 | 0 |
| E entry, u32 | 35 | 26 | 26 | 0 | 9 | 0 |
| E heap span, P | 26 | 0 | 0 | 0 | 26 | 0 |
| E heap span, W | 33 | 0 | 0 | 0 | 33 | 0 |
| E heap span, u32 | 11 | 8 | 8 | 0 | 3 | 0 |
| E heap, P | 29 | 0 | 0 | 0 | 29 | 0 |
| E heap, W | 28 | 0 | 0 | 0 | 28 | 0 |
| E heap, u32 | 13 | 10 | 10 | 0 | 3 | 0 |
| E local, P | 32 | 0 | 0 | 0 | 32 | 0 |
| E local, W | 26 | 0 | 0 | 0 | 26 | 0 |
| E local, u32 | 12 | 10 | 10 | 0 | 2 | 0 |
| E span, P | 27 | 0 | 0 | 0 | 27 | 0 |
| E span, W | 30 | 0 | 0 | 0 | 30 | 0 |
| E span, u32 | 13 | 7 | 7 | 0 | 6 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E none | 67 | 13 | 13 | 0 | 54 | 0 |
| E old copy | 43 | 6 | 6 | 0 | 37 | 0 |
| E other field | 39 | 0 | 0 | 0 | 39 | 0 |
| E same element | 143 | 39 | 39 | 0 | 104 | 0 |
| E same field | 93 | 11 | 11 | 0 | 82 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E defect:the guard of the index is too weak | 250 | 40 | 40 | 0 | 210 | 0 |
| E defect:the number before the write | 135 | 29 | 29 | 0 | 106 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 300 |
| safe | NATIVE | ok |  | 69 |
| safe | CHECK | unsupported | HEAP-LINK-ROOT-PROFILE | 16 |
| unsafe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 196 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 144 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 25 |
| unsafe | CHECK | unsupported | HEAP-LINK-ROOT-PROFILE | 16 |
| unsafe | CHECK | semantic | USIZE-DIVISION-ZERO | 4 |

crash, internal error or wrong result: 0
