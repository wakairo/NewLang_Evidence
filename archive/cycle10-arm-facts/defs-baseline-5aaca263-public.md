| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 62 | 62 | 51 | 0 | 0 | 11 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A if | 22 | 22 | 16 | 0 | 0 | 6 |
| A match | 20 | 20 | 15 | 0 | 0 | 5 |
| A option | 20 | 20 | 20 | 0 | 0 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A difference, end | 6 | 6 | 6 | 0 | 0 | 0 |
| A difference, order | 6 | 6 | 6 | 0 | 0 | 0 |
| A difference, start | 6 | 6 | 6 | 0 | 0 | 0 |
| A product, range | 6 | 6 | 6 | 0 | 0 | 0 |
| A quotient, divisor not zero | 6 | 6 | 6 | 0 | 0 | 0 |
| A quotient, range of the dividend | 6 | 6 | 2 | 0 | 0 | 4 |
| A remainder, divisor not zero | 6 | 6 | 2 | 0 | 0 | 4 |
| A remainder, range | 6 | 6 | 6 | 0 | 0 | 0 |
| A right shift, count | 4 | 4 | 4 | 0 | 0 | 0 |
| A right shift, range | 4 | 4 | 1 | 0 | 0 | 3 |
| A sum, range | 6 | 6 | 6 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A swap:False | 52 | 52 | 46 | 0 | 0 | 6 |
| A swap:True | 10 | 10 | 5 | 0 | 0 | 5 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 62 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 20 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 16 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 11 |
| unsafe | NATIVE | ok |  | 7 |
| unsafe | NATIVE | bad | -O1 mask=18446744073709551615 exit=1 | 4 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 2 |
| unsafe | CHECK | precision | INTEGER-SHIFT-PRECISION | 2 |

crash, internal error or wrong result: 4 354b4ef8d9a0 49ebac3c2a9d a2c729452e97 e4c5b3d1c3b9
