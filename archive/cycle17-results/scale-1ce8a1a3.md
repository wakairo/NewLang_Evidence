| program | lines | --check: result | s | MB | CHECK and C: result | s | MB | line | values |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| web | 950 | ok | 4.26 | 422 | ok | 7.70 | 1787 | NOT met (10 s, 1024 MB) | 10 of 10 runs right (assume clang -O2: path 300, value 300, encode 300, escape 300, chunk 300, route 300, has 300, is 300, head 300, date 853) |
| book | 970 | P13-BRANCH-WORK-LIMIT | 12.01 | 1996 | P13-BRANCH-WORK-LIMIT | 13.18 | 1996 | NOT met (10 s, 1024 MB) |  |
| twice | 764 | ok | 4.94 | 399 | ok | 7.63 | 1379 | NOT met (10 s, 1024 MB) | 8 of 8 runs right (assume clang parser 2: same as the original) |
| calls-3x5 | 7 | ok | 1.28 | 574 | ok | 1.85 | 574 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 3002 calls) |
| calls-2x8 | 11 | ok | 2.76 | 1128 | ok | 3.83 | 1128 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 13312 calls) |
