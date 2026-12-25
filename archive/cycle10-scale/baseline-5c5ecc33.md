| axis | result and CHECK ms at each n | twin with a mistake | native at the largest accepted n |
| --- | --- | --- | --- |
| call/ref-read | 1: 3, 2: 3, 4: 4, 8: 6, 16: 13, 32: 41, 64: 189, 128: 1105, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/span-read | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/mid-read | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/option-read | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/ref-write | 1: 3, 2: 2, 4: 4, 8: 6, 16: 12, 32: 38, 64: 133, 128: 561, 192: host[P3-RESOURCE-LIMIT], 256: host[P3-RESOURCE-LIMIT] | refused | ok |
| call/span-write | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/mid-write | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/option-write | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| call/span-overlap | 1: unsupported[P2-SYNTAX-UNSUPPORTED], 2: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| element/read-ref | 16: 3, 64: 4, 256: 12, 512: 26, 1024: 73 | refused | ok |
| element/read-span | 16: unsupported[P2-SYNTAX-UNSUPPORTED], 64: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| element/write-ref | 16: 5, 64: 14, 256: 103, 512: 351, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/write-span | 16: unsupported[P2-SYNTAX-UNSUPPORTED], 64: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
| element/copy-ref | 16: 9, 64: 23, 256: 176, 512: 615, 1024: host[P3-RESOURCE-LIMIT] | refused | ok |
| element/copy-span | 16: unsupported[P2-SYNTAX-UNSUPPORTED], 64: unsupported[P2-SYNTAX-UNSUPPORTED] | refused |  |
