# 隠した分の合計（候補 58cf238b）

| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 770 | 308 | 308 | 0 | 462 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 308 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 132 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 132 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 66 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 220 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 220 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 220 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 110 |


| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 62 | 62 | 62 | 0 | 0 | 0 |

| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 62 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 24 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 20 |
| unsafe | CHECK | precision | USIZE-ADDITION-PRECISION | 11 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 5 |
| unsafe | CHECK | precision | INTEGER-SHIFT-PRECISION | 2 |

