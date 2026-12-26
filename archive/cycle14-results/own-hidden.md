exact values, no failed allocation: 703 of 703 run

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O | 879 | 703 | 703 | 0 | 176 | 0 |

| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O direct, early, direct | 77 | 77 | 77 | 0 | 0 | 0 |
| O direct, early, join | 20 | 20 | 20 | 0 | 0 | 0 |
| O direct, early, local | 63 | 25 | 25 | 0 | 38 | 0 |
| O direct, normal, direct | 63 | 63 | 63 | 0 | 0 | 0 |
| O direct, normal, join | 19 | 19 | 19 | 0 | 0 | 0 |
| O direct, normal, local | 39 | 21 | 21 | 0 | 18 | 0 |
| O relay, early, direct | 78 | 78 | 78 | 0 | 0 | 0 |
| O relay, early, join | 34 | 34 | 34 | 0 | 0 | 0 |
| O relay, early, local | 67 | 36 | 36 | 0 | 31 | 0 |
| O relay, normal, direct | 70 | 70 | 70 | 0 | 0 | 0 |
| O relay, normal, join | 26 | 26 | 26 | 0 | 0 | 0 |
| O relay, normal, local | 35 | 16 | 16 | 0 | 19 | 0 |
| O rewrap, early, direct | 45 | 45 | 45 | 0 | 0 | 0 |
| O rewrap, early, join | 37 | 37 | 37 | 0 | 0 | 0 |
| O rewrap, early, local | 77 | 37 | 37 | 0 | 40 | 0 |
| O rewrap, normal, direct | 32 | 32 | 32 | 0 | 0 | 0 |
| O rewrap, normal, join | 34 | 34 | 34 | 0 | 0 | 0 |
| O rewrap, normal, local | 63 | 33 | 33 | 0 | 30 | 0 |

| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O always - | 80 | 80 | 80 | 0 | 0 | 0 |
| O borrow - | 92 | 92 | 92 | 0 | 0 | 0 |
| O fresh nested | 60 | 0 | 0 | 0 | 60 | 0 |
| O fresh option | 59 | 59 | 59 | 0 | 0 | 0 |
| O fresh sum | 60 | 60 | 60 | 0 | 0 | 0 |
| O success both | 108 | 108 | 108 | 0 | 0 | 0 |
| O success nested | 116 | 0 | 0 | 0 | 116 | 0 |
| O success option | 101 | 101 | 101 | 0 | 0 | 0 |
| O success plain | 102 | 102 | 102 | 0 | 0 | 0 |
| O success sum | 101 | 101 | 101 | 0 | 0 | 0 |

| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O heap | 260 | 213 | 213 | 0 | 47 | 0 |
| O pack | 279 | 224 | 224 | 0 | 55 | 0 |
| O two | 340 | 266 | 266 | 0 | 74 | 0 |

| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O defect:back half | 17 | 13 | 13 | 0 | 4 | 0 |
| O defect:callee fails half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:callee frees and returns it | 42 | 32 | 32 | 0 | 10 | 0 |
| O defect:callee half | 22 | 18 | 18 | 0 | 4 | 0 |
| O defect:callee keeps it | 64 | 54 | 54 | 0 | 10 | 0 |
| O defect:callee keeps it when it fails | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:early half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:end half | 4 | 4 | 4 | 0 | 0 | 0 |
| O defect:first part lost | 11 | 7 | 7 | 0 | 4 | 0 |
| O defect:kept after a borrow | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:kept after a borrow, early | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:kept after the failure | 53 | 42 | 42 | 0 | 11 | 0 |
| O defect:lost beside the inner sum | 10 | 0 | 0 | 0 | 10 | 0 |
| O defect:lost on the way | 53 | 42 | 42 | 0 | 11 | 0 |
| O defect:lost when it fails late | 31 | 21 | 21 | 0 | 10 | 0 |
| O defect:moved while it is lent | 12 | 12 | 12 | 0 | 0 | 0 |
| O defect:new half | 15 | 11 | 11 | 0 | 4 | 0 |
| O defect:new part lost | 3 | 3 | 3 | 0 | 0 | 0 |
| O defect:other owner lost | 107 | 87 | 87 | 0 | 20 | 0 |
| O defect:other owner lost, early | 109 | 87 | 87 | 0 | 22 | 0 |
| O defect:other owner lost, no memory | 76 | 66 | 66 | 0 | 10 | 0 |
| O defect:released twice | 96 | 75 | 75 | 0 | 21 | 0 |
| O defect:skip half | 3 | 0 | 0 | 0 | 3 | 0 |
| O defect:the new one is kept | 43 | 32 | 32 | 0 | 11 | 0 |
| O defect:used after it was given | 64 | 53 | 53 | 0 | 11 | 0 |
| O fact:P | 219 | 177 | 177 | 0 | 42 | 0 |
| O fact:u32 | 224 | 180 | 180 | 0 | 44 | 0 |
| O fact:u8 | 208 | 162 | 162 | 0 | 46 | 0 |
| O fact:usize | 228 | 184 | 184 | 0 | 44 | 0 |
| O mix:alone | 293 | 232 | 232 | 0 | 61 | 0 |
| O mix:another owner | 586 | 471 | 471 | 0 | 115 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 703 |
| safe | CHECK | unsupported | SUM-PAYLOAD-PROFILE | 176 |
| unsafe | CHECK | semantic | P5-SCOPE-OBLIGATION | 292 |
| unsafe | CHECK | semantic | P6-AVAILABILITY-JOIN | 229 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 179 |
| unsafe | CHECK | unsupported | SUM-PAYLOAD-PROFILE | 176 |
| unsafe | CHECK | semantic | P3-REF-CONFLICT | 3 |

crash, internal error or wrong result: 0
