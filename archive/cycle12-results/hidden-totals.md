## loops
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 384 | 261 | 232 | 29 | 123 | 0 |
| B | 16 | 16 | 16 | 0 | 0 | 0 |
| G | 52 | 43 | 43 | 0 | 9 | 0 |


| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 320 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 123 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 9 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 387 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 46 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 16 |
| unsafe | CHECK | precision | P14-CONTINUE-RANGE | 2 |
| unsafe | CHECK | precision | P14-CONTINUE-COPY | 1 |

crash, internal error or wrong result: 0
## places
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 480 | 432 | 432 | 0 | 48 | 0 |


| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 432 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 16 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 16 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 16 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 160 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 160 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 160 |

crash, internal error or wrong result: 0
## shapes
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 677 | 508 | 503 | 5 | 169 | 0 |


| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 508 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 65 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 60 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 44 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 244 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 225 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 208 |

crash, internal error or wrong result: 0
## copy
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 173 | 142 | 142 | 0 | 31 | 0 |


| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 142 |
| safe | CHECK | host | P3-RESOURCE-LIMIT | 31 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 94 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 40 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 12 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 12 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 12 |
| unsafe | CHECK | semantic | SPAN-COPY-WRITE | 2 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 1 |

crash, internal error or wrong result: 0
## split
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 31 | 31 | 31 | 0 | 0 | 0 |


| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 31 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 21 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 10 |

crash, internal error or wrong result: 0
## entry
| check | pairs | kept: right | broken: stopped, kept right | MISSED | poor diagnostic |
| --- | ---: | ---: | ---: | ---: | ---: |
| check 1 | 175 | 175 | 175 | 0 | 0 |
| check 2 | 201 | 201 | 201 | 0 | 0 |
| check 3 | 278 | 278 | 278 | 0 | 0 |
| check 4 | 188 | 188 | 188 | 0 | 0 |
| check 5 | 220 | 220 | 220 | 0 | 0 |
| kept: NULL is None | 155 | 155 | 0 | 0 | 0 |
| kept: Option<V> inside a written range | 45 | 45 | 0 | 0 | 0 |
| kept: count 0 | 201 | 201 | 0 | 0 | 0 |
| kept: empty string | 21 | 21 | 0 | 0 | 0 |
| kept: long string | 21 | 21 | 0 | 0 | 0 |
| kept: overlap that is allowed | 223 | 223 | 0 | 0 | 0 |
| kept: page end | 330 | 330 | 0 | 0 | 0 |
| kept: the last 0 is free | 8 | 8 | 0 | 0 | 0 |
| kept: values | 990 | 990 | 0 | 0 | 0 |

calls that did not do what the text says: {}
