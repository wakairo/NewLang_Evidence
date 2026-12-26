| | the ref is | units | result |
| --- | --- | ---: | --- |
| right, clang | called by a function nobody calls | 40 | C does not compile: unknown type name 'nl_type_N': 32; ok: 8 |
| right, clang | declared, not called | 40 | C does not compile: unknown type name 'nl_type_N': 32; ok: 8 |
| right, clang | given to C | 40 | ok: 40 |
| right, clang | given to C in a loop | 40 | ok: 40 |
| right, clang | given to C in one arm | 40 | ok: 40 |
| right, clang | given to C through a function | 40 | ok: 40 |
| right, clang | only received | 40 | C does not compile: unknown type name 'nl_type_N': 32; ok: 8 |
| right, clang | relayed | 40 | C does not compile: unknown type name 'nl_type_N': 32; ok: 8 |
| right, clang | relayed twice | 40 | C does not compile: unknown type name 'nl_type_N': 32; ok: 8 |
| right, gcc-14 | called by a function nobody calls | 40 | C does not compile: unknown type name ‘nl_type_N’: 32; ok: 8 |
| right, gcc-14 | declared, not called | 40 | C does not compile: unknown type name ‘nl_type_N’: 32; ok: 8 |
| right, gcc-14 | given to C | 40 | ok: 40 |
| right, gcc-14 | given to C in a loop | 40 | ok: 40 |
| right, gcc-14 | given to C in one arm | 40 | ok: 40 |
| right, gcc-14 | given to C through a function | 40 | ok: 40 |
| right, gcc-14 | only received | 40 | C does not compile: unknown type name ‘nl_type_N’: 32; ok: 8 |
| right, gcc-14 | relayed | 40 | C does not compile: unknown type name ‘nl_type_N’: 32; ok: 8 |
| right, gcc-14 | relayed twice | 40 | C does not compile: unknown type name ‘nl_type_N’: 32; ok: 8 |
| wrong: other type | given to C | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: other type | given to C in a loop | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: other type | given to C in one arm | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: other type | given to C through a function | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: other type | relayed | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: other type | relayed twice | 24 | refused P3-TYPE-MISMATCH: 24 |
| wrong: read | given to C | 20 | refused P3-TYPE-MISMATCH: 20 |
| wrong: read | given to C in a loop | 20 | refused P3-TYPE-MISMATCH: 20 |
| wrong: read | given to C in one arm | 20 | refused P3-TYPE-MISMATCH: 20 |
| wrong: read | given to C through a function | 20 | refused P3-TYPE-MISMATCH: 20 |
| wrong: read | relayed | 20 | refused P3-TYPE-MISMATCH: 20 |
| wrong: read | relayed twice | 20 | refused P3-TYPE-MISMATCH: 20 |
