exact values, no failed allocation: 705 of 705 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O | 879 | 705 | 705 | 0 | 174 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O direct, early, direct | 98 | 98 | 98 | 0 | 0 | 0 |
| O direct, early, join | 25 | 25 | 25 | 0 | 0 | 0 |
| O direct, early, local | 71 | 33 | 33 | 0 | 38 | 0 |
| O direct, normal, direct | 54 | 54 | 54 | 0 | 0 | 0 |
| O direct, normal, join | 31 | 31 | 31 | 0 | 0 | 0 |
| O direct, normal, local | 59 | 25 | 25 | 0 | 34 | 0 |
| O relay, early, direct | 95 | 95 | 95 | 0 | 0 | 0 |
| O relay, early, join | 33 | 33 | 33 | 0 | 0 | 0 |
| O relay, early, local | 48 | 21 | 21 | 0 | 27 | 0 |
| O relay, normal, direct | 58 | 58 | 58 | 0 | 0 | 0 |
| O relay, normal, join | 24 | 24 | 24 | 0 | 0 | 0 |
| O relay, normal, local | 43 | 24 | 24 | 0 | 19 | 0 |
| O rewrap, early, direct | 28 | 28 | 28 | 0 | 0 | 0 |
| O rewrap, early, join | 33 | 33 | 33 | 0 | 0 | 0 |
| O rewrap, early, local | 65 | 37 | 37 | 0 | 28 | 0 |
| O rewrap, normal, direct | 30 | 30 | 30 | 0 | 0 | 0 |
| O rewrap, normal, join | 26 | 26 | 26 | 0 | 0 | 0 |
| O rewrap, normal, local | 58 | 30 | 30 | 0 | 28 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O always - | 80 | 80 | 80 | 0 | 0 | 0 |
| O borrow - | 92 | 92 | 92 | 0 | 0 | 0 |
| O fresh nested | 59 | 0 | 0 | 0 | 59 | 0 |
| O fresh option | 60 | 60 | 60 | 0 | 0 | 0 |
| O fresh sum | 59 | 59 | 59 | 0 | 0 | 0 |
| O success both | 109 | 109 | 109 | 0 | 0 | 0 |
| O success nested | 115 | 0 | 0 | 0 | 115 | 0 |
| O success option | 102 | 102 | 102 | 0 | 0 | 0 |
| O success plain | 101 | 101 | 101 | 0 | 0 | 0 |
| O success sum | 102 | 102 | 102 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O heap | 271 | 213 | 213 | 0 | 58 | 0 |
| O pack | 252 | 202 | 202 | 0 | 50 | 0 |
| O two | 356 | 290 | 290 | 0 | 66 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O defect:back half | 18 | 15 | 15 | 0 | 3 | 0 |
| O defect:callee fails half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:callee frees and returns it | 42 | 31 | 31 | 0 | 11 | 0 |
| O defect:callee half | 21 | 18 | 18 | 0 | 3 | 0 |
| O defect:callee keeps it | 65 | 54 | 54 | 0 | 11 | 0 |
| O defect:callee keeps it when it fails | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:early half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:end half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:first part lost | 10 | 7 | 7 | 0 | 3 | 0 |
| O defect:kept after a borrow | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:kept after a borrow, early | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:kept after the failure | 52 | 42 | 42 | 0 | 10 | 0 |
| O defect:lost beside the inner sum | 11 | 0 | 0 | 0 | 11 | 0 |
| O defect:lost on the way | 52 | 42 | 42 | 0 | 10 | 0 |
| O defect:lost when it fails late | 32 | 21 | 21 | 0 | 11 | 0 |
| O defect:moved while it is lent | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:new half | 13 | 10 | 10 | 0 | 3 | 0 |
| O defect:new part lost | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:other owner lost | 109 | 87 | 87 | 0 | 22 | 0 |
| O defect:other owner lost, early | 107 | 87 | 87 | 0 | 20 | 0 |
| O defect:other owner lost, no memory | 77 | 66 | 66 | 0 | 11 | 0 |
| O defect:released twice | 96 | 75 | 75 | 0 | 21 | 0 |
| O defect:skip half | 4 | 0 | 0 | 0 | 4 | 0 |
| O defect:the new one is kept | 41 | 31 | 31 | 0 | 10 | 0 |
| O defect:used after it was given | 65 | 55 | 55 | 0 | 10 | 0 |
| O fact:P | 210 | 175 | 175 | 0 | 35 | 0 |
| O fact:u32 | 224 | 178 | 178 | 0 | 46 | 0 |
| O fact:u8 | 218 | 174 | 174 | 0 | 44 | 0 |
| O fact:usize | 227 | 178 | 178 | 0 | 49 | 0 |
| O mix:alone | 282 | 219 | 219 | 0 | 63 | 0 |
| O mix:another owner | 597 | 486 | 486 | 0 | 111 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 705 |
| safe | CHECK | unsupported | SUM-PAYLOAD-PROFILE | 174 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 291 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 230 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 179 |
| unsafe | CHECK | unsupported | SUM-PAYLOAD-PROFILE | 174 |
| unsafe | CHECK | semantic | P3-REF-CONFLICT | 5 |

crash, internal error or wrong result: 0
