| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 770 | 308 | 284 | 0 | 462 | 24 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 308 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 132 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 66 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 217 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 212 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 210 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 107 |
| unsafe | NATIVE | bad | -O2 mask=0 exit=-6 | 12 |
| unsafe | NATIVE | ok |  | 8 |
| unsafe | NATIVE | bad | -O1 mask=18446744073709551615 exit=1 | 4 |

