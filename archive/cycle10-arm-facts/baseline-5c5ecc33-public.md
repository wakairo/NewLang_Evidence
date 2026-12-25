| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 770 | 308 | 276 | 0 | 462 | 32 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A if | 308 | 154 | 137 | 0 | 154 | 17 |
| A loop | 154 | 0 | 0 | 0 | 154 | 0 |
| A match | 308 | 154 | 139 | 0 | 154 | 15 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A add-const | 110 | 44 | 41 | 0 | 66 | 3 |
| A add-rel | 110 | 44 | 41 | 0 | 66 | 3 |
| A index-const | 110 | 44 | 39 | 0 | 66 | 5 |
| A index-rel | 110 | 44 | 41 | 0 | 66 | 3 |
| A sub-rel | 110 | 44 | 39 | 0 | 66 | 5 |
| A subspan-const | 110 | 44 | 37 | 0 | 66 | 7 |
| A subspan-rel | 110 | 44 | 38 | 0 | 66 | 6 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A const | 210 | 84 | 69 | 0 | 126 | 15 |
| A number | 210 | 84 | 67 | 0 | 126 | 17 |
| A option | 210 | 84 | 84 | 0 | 126 | 0 |
| A option-none | 140 | 56 | 56 | 0 | 84 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A after:compared | 398 | 154 | 122 | 0 | 244 | 32 |
| A after:unused | 372 | 154 | 154 | 0 | 218 | 0 |
| A arguments:known | 375 | 143 | 130 | 0 | 232 | 13 |
| A arguments:unknown | 395 | 165 | 146 | 0 | 230 | 19 |
| A depth:2 | 280 | 112 | 112 | 0 | 168 | 0 |
| A depth:3 | 490 | 196 | 164 | 0 | 294 | 32 |
| A exit:break | 308 | 0 | 0 | 0 | 308 | 0 |
| A exit:return | 462 | 308 | 276 | 0 | 154 | 32 |
| A missing:inner | 213 | 76 | 76 | 0 | 137 | 0 |
| A missing:outer | 557 | 232 | 200 | 0 | 325 | 32 |
| A outer:if | 308 | 154 | 137 | 0 | 154 | 17 |
| A outer:loop | 154 | 0 | 0 | 0 | 154 | 0 |
| A outer:match | 308 | 154 | 139 | 0 | 154 | 15 |
| A swap:False | 385 | 154 | 137 | 0 | 231 | 17 |
| A swap:True | 385 | 154 | 139 | 0 | 231 | 15 |
| A value:const | 210 | 84 | 69 | 0 | 126 | 15 |
| A value:number | 210 | 84 | 67 | 0 | 126 | 17 |
| A value:option | 210 | 84 | 84 | 0 | 126 | 0 |
| A value:option-none | 140 | 56 | 56 | 0 | 84 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 308 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 132 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 132 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 66 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 214 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 212 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 207 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 105 |
| unsafe | NATIVE | ok |  | 16 |
| unsafe | NATIVE | bad | -O2 mask=0 exit=-6 | 13 |
| unsafe | NATIVE | bad | -O1 mask=18446744073709551615 exit=1 | 3 |

crash, internal error or wrong result: 16 e7a39af3aec6 e14e9bbffdc7 8ad144430138 4548f629455b f70ad6045593 34bf284ca2aa 94a8f9fe2dcd 45039200c67f 6e6628146996 3b94c5f9ecec 3c5d1928e00f 1217357933d5 23256575a7ff 8243f9dc1a4b 7d42b7edbb9b 3af1d3671fc9
