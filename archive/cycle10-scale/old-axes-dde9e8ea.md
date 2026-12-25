| axis | first refused n | diagnostic | largest accepted n | CHECK ms there | CHECK time growth | twin with a mistake | native there |
| --- | --- | --- | ---: | ---: | --- | --- | --- |
| if/value | 33 (2,131 chars) | host[P3-RESOURCE-LIMIT] | 32 | 20 | x2.7 from 16 to 32 |  | ok |
| if/unit | 33 (2,304 chars) | host[P3-RESOURCE-LIMIT] | 32 | 47 | x4.1 from 16 to 32 |  | ok |
| if/return | 33 (2,011 chars) | host[P3-RESOURCE-LIMIT] | 32 | 36 | x4.1 from 16 to 32 |  | ok |
| if/link-undone | 5 (4,132 chars) | precision[CONTROL-PATH-LIMIT] | 4 | 586 | x7.1 from 2 to 4 |  | ok |
| call/scalar | 129 (6,597 chars) | host[P3-RESOURCE-LIMIT] | 128 | 1033 | x5.3 from 64 to 128 |  | ok |
| call/closed | none up to 64 (3,745 chars, stopped: slow) |  | 64 | 3151 | x2.4 from 32 to 64 | refused at all 7 | ok |
| call/no-choice | 65 (3,736 chars) | host[P3-RESOURCE-LIMIT] | 64 | 732 | x2.5 from 32 to 64 |  | ok |
| call/value-choice | 65 (3,805 chars) | host[P3-RESOURCE-LIMIT] | 64 | 740 | x2.7 from 32 to 64 |  | ok |
| call/left | 5 (3,892 chars) | precision[CONTROL-PATH-LIMIT] | 4 | 384 | x6.8 from 2 to 4 | refused at all 5 | ok |
| call/linked | 64 (5,742 chars) | host[P3-RESOURCE-LIMIT] | 63 | 269 | x5.5 from 16 to 63 | refused at all 38 | ok |
| element/loop | none up to 256 (2,243 chars) |  | 256 | 24 | x1.7 from 128 to 256 |  | ok |
| element/read | none up to 256 (2,107 chars) |  | 256 | 10 | x2.0 from 128 to 256 | refused at all 9 | ok |
| held/insert | 3 (3,862 chars) | precision[CONTROL-PATH-LIMIT] | 2 | 84 | x3.6 from 1 to 2 | refused at all 4 | ok |
| held/pairs | 22 (26,628 chars) | host[P2-NODE-LIMIT] | 21 | 669 | x7.2 from 8 to 21 | refused at all 12 | ok |
| held/values | 33 (3,048 chars) | host[P3-RESOURCE-LIMIT] | 32 | 45 | x3.2 from 16 to 32 |  | ok |
