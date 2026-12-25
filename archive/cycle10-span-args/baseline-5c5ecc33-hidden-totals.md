| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 145 | 23 | 23 | 0 | 122 | 0 |
| C | 25 | 0 | 0 | 0 | 25 | 0 |
| R | 30 | 1 | 1 | 0 | 29 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | CHECK | unsupported | P2-SYNTAX-UNSUPPORTED | 159 |
| safe | NATIVE | ok |  | 24 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 10 |
| safe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 4 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 2 |
| safe | CHECK | semantic | INTEGER-ARITHMETIC-RANGE | 1 |
| unsafe | CHECK | unsupported | P2-SYNTAX-UNSUPPORTED | 159 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 29 |
| unsafe | CHECK | precision | P7-SINGULAR-REF-PRECISION | 4 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 3 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 2 |
| unsafe | CHECK | semantic | P8-EXIT-DEPENDENCY | 1 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 1 |
| unsafe | CHECK | semantic | INTEGER-ARITHMETIC-RANGE | 1 |

crash, internal error or wrong result: 0
