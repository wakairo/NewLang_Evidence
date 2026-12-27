| program | lines | --check: result | s | MB | CHECK and C: result | s | MB | line | values |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| web | 950 | ok | 10.99 | 1987 | ok | 18.89 | 7231 | NOT met (10 s, 1024 MB) | 10 of 10 runs right (assume clang -O2: path 300, value 300, encode 300, escape 300, chunk 300, route 300, has 300, is 300, head 300, date 853) |
| book | 970 | P3-OUT-OF-MEMORY | 41.58 | 12286 | P3-OUT-OF-MEMORY | 41.80 | 12286 | NOT met (10 s, 1024 MB) |  |
| twice | 764 | ok | 10.81 | 1706 | ok | 16.50 | 5442 | NOT met (10 s, 1024 MB) | 8 of 8 runs right (assume clang parser 2: same as the original) |
| calls-3x5 | 7 | ok | 2.25 | 1732 | ok | 3.25 | 1732 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 3002 calls) |
| calls-2x8 | 11 | ok | 4.73 | 3448 | ok | 6.86 | 3448 | NOT met (1 s, 1024 MB) | 6 of 6 runs right (assume clang -O2: 13312 calls) |
| cause | step | lines | bodies | result | s | times the step before | MB |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| lines | 125 | 136 | 25 | ok | 0.122 |  | 53 |
| lines | 250 | 279 | 51 | ok | 0.359 | 2.9 | 160 |
| lines | 500 | 554 | 101 | ok | 0.851 | 2.4 | 541 |
| lines | 1000 | 1104 | 201 | ok | 3.144 | 3.7 | 1999 |
| calls | 1 | 26 | 6 | ok | 0.023 |  | 14 |
| calls | 2 | 27 | 8 | ok | 0.035 | 1.5 | 18 |
| calls | 4 | 29 | 12 | ok | 0.068 | 2.0 | 27 |
| calls | 8 | 33 | 20 | ok | 0.166 | 2.4 | 48 |
| calls | 16 | 41 | 36 | ok | 0.305 | 1.8 | 106 |
| calls | 32 | 57 | 68 | ok | 0.755 | 2.5 | 282 |
| calls | 64 | 89 | 132 | ok | 2.200 | 2.9 | 875 |
| calls | 120 | 145 | 244 | ok | 8.266 | 3.8 | 2687 |
| depth | 1 | 3 | 11 | ok | 0.006 |  | 10 |
| depth | 2 | 4 | 22 | ok | 0.008 | 1.2 | 10 |
| depth | 3 | 5 | 45 | ok | 0.013 | 1.7 | 13 |
| depth | 4 | 6 | 92 | ok | 0.030 | 2.3 | 23 |
| depth | 5 | 7 | 187 | ok | 0.076 | 2.5 | 55 |
| depth | 6 | 8 | 378 | ok | 0.242 | 3.2 | 165 |
| depth | 7 | 9 | 761 | ok | 0.870 | 3.6 | 568 |
| depth | 8 | 10 | 1528 | ok | 3.332 | 3.8 | 2107 |
| depth | 9 | 11 | 3063 | ok | 13.691 | 4.1 | 8105 |
| depth | 10 | 12 | 6134 | P3-OUT-OF-MEMORY | 43.343 | 3.2 | 12286 |
