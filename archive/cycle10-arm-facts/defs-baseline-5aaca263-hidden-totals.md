| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 62 | 62 | 51 | 0 | 0 | 11 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 62 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 20 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 17 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 11 |
| unsafe | NATIVE | ok |  | 8 |
| unsafe | NATIVE | bad | -O1 mask=18446744073709551615 exit=1 | 3 |
| unsafe | CHECK | precision | INTEGER-SHIFT-PRECISION | 2 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 1 |

