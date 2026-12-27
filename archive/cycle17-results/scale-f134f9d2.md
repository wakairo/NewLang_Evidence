| program | lines | --check: result | s | MB | CHECK and C: result | s | MB | line | values |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| web | 950 | ok | 4.14 | 415 | ok | 7.30 | 1769 | NOT met (10 s, 1024 MB) | 10 of 10 runs right (assume clang -O2: path 300, value 300, encode 300, escape 300, chunk 300, route 300, has 300, is 300, head 300, date 853) |
| book | 970 | P13-BRANCH-WORK-LIMIT | 11.50 | 1974 | P13-BRANCH-WORK-LIMIT | 11.14 | 1974 | NOT met (10 s, 1024 MB) |  |
| twice | 764 | ok | 4.85 | 392 | ok | 6.88 | 1370 | NOT met (10 s, 1024 MB) | 8 of 8 runs right (assume clang parser 2: same as the original) |
| calls-3x5 | 7 | ok | 1.27 | 559 | ok | 1.82 | 559 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 3002 calls) |
| calls-2x8 | 11 | ok | 2.70 | 1107 | ok | 3.86 | 1120 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 13312 calls) |
