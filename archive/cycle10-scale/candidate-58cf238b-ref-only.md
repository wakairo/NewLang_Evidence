| axis | result and CHECK ms at each n | twin with a mistake | native at the largest accepted n |
| --- | --- | --- | --- |
| call/ref-read | 1: 2, 2: 2, 4: 3, 8: 5, 16: 15, 32: 40, 64: 169, 128: 931, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/ref-write | 1: 2, 2: 2, 4: 3, 8: 5, 16: 10, 32: 33, 64: 107, 128: 402, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/read-ref | 16: 3, 64: 3, 256: 10, 512: 25, 1024: 77 | refused | ok |
| element/write-ref | 16: 5, 64: 11, 256: 85, 512: 289, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/copy-ref | 16: 7, 64: 20, 256: 171, 512: 593, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
