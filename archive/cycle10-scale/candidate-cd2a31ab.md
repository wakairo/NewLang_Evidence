| axis | result and CHECK ms at each n | twin with a mistake | native at the largest accepted n |
| --- | --- | --- | --- |
| call/ref-read | 1: 2, 2: 3, 4: 4, 8: 7, 16: 17, 32: 59, 64: 248, 128: 1233, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/span-read | 1: 2, 2: 3, 4: 3, 8: 7, 16: 18, 32: 52, 64: 273, 128: 1853, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/mid-read | 1: 3, 2: 3, 4: 5, 8: 9, 16: 23, 32: 77, 64: 385, 128: 2173, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/option-read | 1: 3, 2: 3, 4: 5, 8: 10, 16: 24, 32: 79, 64: 411, 128: 2405, 192: host[P3-RESOURCE-LIMIT], 256: host[P2-NODE-LIMIT] | refused | ok |
| call/ref-write | 1: 3, 2: 2, 4: 3, 8: 6, 16: 13, 32: 41, 64: 142, 128: 571, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/span-write | 1: 3, 2: 3, 4: 4, 8: 7, 16: 19, 32: 68, 64: 207, 128: 846, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/mid-write | 1: 3, 2: 3, 4: 5, 8: 10, 16: 25, 32: 79, 64: 262, 128: 1153, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/option-write | 1: 3, 2: 4, 4: 7, 8: 13, 16: 34, 32: 113, 64: 386, 128: 1444, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/span-overlap | 1: 3, 2: 4, 4: 7, 8: 21, 16: 65, 32: 266, 64: 1435, 128: 8044, 192: host[P3-RESOURCE-LIMIT], 256: host[P2-NODE-LIMIT] | refused | ok |
| element/read-ref | 16: 3, 64: 3, 256: 10, 512: 24, 1024: 74 | refused | ok |
| element/read-span | 16: 3, 64: 4, 256: 13, 512: 35, 1024: 105 | refused | ok |
| element/write-ref | 16: 5, 64: 15, 256: 100, 512: 352, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/write-span | 16: 5, 64: 14, 256: 113, 512: 401, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/copy-ref | 16: 8, 64: 25, 256: 191, 512: 712, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/copy-span | 16: 7, 64: 24, 256: 214, 512: 795, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
