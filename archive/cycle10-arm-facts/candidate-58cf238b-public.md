| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 770 | 308 | 308 | 0 | 462 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A if | 308 | 154 | 154 | 0 | 154 | 0 |
| A loop | 154 | 0 | 0 | 0 | 154 | 0 |
| A match | 308 | 154 | 154 | 0 | 154 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A add-const | 110 | 44 | 44 | 0 | 66 | 0 |
| A add-rel | 110 | 44 | 44 | 0 | 66 | 0 |
| A index-const | 110 | 44 | 44 | 0 | 66 | 0 |
| A index-rel | 110 | 44 | 44 | 0 | 66 | 0 |
| A sub-rel | 110 | 44 | 44 | 0 | 66 | 0 |
| A subspan-const | 110 | 44 | 44 | 0 | 66 | 0 |
| A subspan-rel | 110 | 44 | 44 | 0 | 66 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A const | 210 | 84 | 84 | 0 | 126 | 0 |
| A number | 210 | 84 | 84 | 0 | 126 | 0 |
| A option | 210 | 84 | 84 | 0 | 126 | 0 |
| A option-none | 140 | 56 | 56 | 0 | 84 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A after:compared | 398 | 154 | 154 | 0 | 244 | 0 |
| A after:unused | 372 | 154 | 154 | 0 | 218 | 0 |
| A arguments:known | 375 | 143 | 143 | 0 | 232 | 0 |
| A arguments:unknown | 395 | 165 | 165 | 0 | 230 | 0 |
| A depth:2 | 280 | 112 | 112 | 0 | 168 | 0 |
| A depth:3 | 490 | 196 | 196 | 0 | 294 | 0 |
| A exit:break | 308 | 0 | 0 | 0 | 308 | 0 |
| A exit:return | 462 | 308 | 308 | 0 | 154 | 0 |
| A missing:inner | 213 | 76 | 76 | 0 | 137 | 0 |
| A missing:outer | 557 | 232 | 232 | 0 | 325 | 0 |
| A outer:if | 308 | 154 | 154 | 0 | 154 | 0 |
| A outer:loop | 154 | 0 | 0 | 0 | 154 | 0 |
| A outer:match | 308 | 154 | 154 | 0 | 154 | 0 |
| A swap:False | 385 | 154 | 154 | 0 | 231 | 0 |
| A swap:True | 385 | 154 | 154 | 0 | 231 | 0 |
| A value:const | 210 | 84 | 84 | 0 | 126 | 0 |
| A value:number | 210 | 84 | 84 | 0 | 126 | 0 |
| A value:option | 210 | 84 | 84 | 0 | 126 | 0 |
| A value:option-none | 140 | 56 | 56 | 0 | 84 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 308 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 132 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 132 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 66 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 220 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 220 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 220 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 110 |

crash, internal error or wrong result: 0
