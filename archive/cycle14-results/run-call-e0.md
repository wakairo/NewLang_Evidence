| unit | C compiler | kind | result | |
| --- | --- | --- | --- | --- |
| value u8 | gcc-14 | run | right |  |
| value u16 | gcc-14 | run | right |  |
| value u32 | gcc-14 | run | right |  |
| value u64 | gcc-14 | run | right |  |
| value i8 | gcc-14 | run | right |  |
| value i16 | gcc-14 | run | right |  |
| value i32 | gcc-14 | run | right |  |
| value i64 | gcc-14 | run | right |  |
| value usize | gcc-14 | run | right |  |
| value bool | gcc-14 | run | right |  |
| order and number of calls | gcc-14 | run | right |  |
| two answers of one call | gcc-14 | run | right |  |
| only the arm that runs | gcc-14 | run | right |  |
| written range is read again | gcc-14 | run | right |  |
| a local is written | gcc-14 | run | right |  |
| a fixed array | gcc-14 | run | right |  |
| empty range u8 | gcc-14 | run | right |  |
| empty range u32 | gcc-14 | run | right |  |
| empty range u64 | gcc-14 | run | right |  |
| Some of an empty range | gcc-14 | run | right |  |
| an empty HeapArray | gcc-14 | run | right |  |
| an object passes through | gcc-14 | run | right |  |
| other names on the C side | gcc-14 | run | right |  |
| char and void on the C side | gcc-14 | run | right |  |
| overlap: apart | gcc-14 | run | right |  |
| overlap: the same | gcc-14 | trap | right |  |
| overlap: one byte | gcc-14 | trap | right |  |
| overlap: one byte, both written | gcc-14 | trap | right |  |
| overlap: inside | gcc-14 | trap | right |  |
| overlap: around | gcc-14 | trap | right |  |
| overlap: an empty one inside | gcc-14 | run | right |  |
| overlap: parts, by a number | gcc-14 | run | right |  |
| overlap: parts that meet, by a number | gcc-14 | trap | right |  |
| overlap: both are read | gcc-14 | run | right |  |
| objects: two objects | gcc-14 | run | right |  |
| objects: one object, both written | gcc-14 | trap | right |  |
| objects: one object, one written | gcc-14 | trap | right |  |
| objects: one object, both read | gcc-14 | run | right |  |
| header: agrees | gcc-14 | run | right |  |
| header: const is missing | gcc-14 | mismatch | right |  |
| header: other elements | gcc-14 | mismatch | right |  |
| header: one argument less | gcc-14 | mismatch | right |  |
| header: one argument more | gcc-14 | mismatch | right |  |
| header: smaller argument | gcc-14 | mismatch | right |  |
| header: other sign | gcc-14 | mismatch | right |  |
| header: larger result | gcc-14 | mismatch | right |  |
| header: no result | gcc-14 | mismatch | right |  |
| header: no prototype | gcc-14 | mismatch | right |  |
| header: not declared | gcc-14 | mismatch | right |  |
| header: length as unsigned | gcc-14 | mismatch | right |  |
| header: a result that unit hides | gcc-14 | mismatch | right |  |
| value u8 | clang | run | right |  |
| value u16 | clang | run | right |  |
| value u32 | clang | run | right |  |
| value u64 | clang | run | right |  |
| value i8 | clang | run | right |  |
| value i16 | clang | run | right |  |
| value i32 | clang | run | right |  |
| value i64 | clang | run | right |  |
| value usize | clang | run | right |  |
| value bool | clang | run | right |  |
| order and number of calls | clang | run | right |  |
| two answers of one call | clang | run | right |  |
| only the arm that runs | clang | run | right |  |
| written range is read again | clang | run | right |  |
| a local is written | clang | run | right |  |
| a fixed array | clang | run | right |  |
| empty range u8 | clang | run | right |  |
| empty range u32 | clang | run | right |  |
| empty range u64 | clang | run | right |  |
| Some of an empty range | clang | run | right |  |
| an empty HeapArray | clang | run | right |  |
| an object passes through | clang | run | right |  |
| other names on the C side | clang | run | right |  |
| char and void on the C side | clang | run | right |  |
| overlap: apart | clang | run | right |  |
| overlap: the same | clang | trap | right |  |
| overlap: one byte | clang | trap | right |  |
| overlap: one byte, both written | clang | trap | right |  |
| overlap: inside | clang | trap | right |  |
| overlap: around | clang | trap | right |  |
| overlap: an empty one inside | clang | run | right |  |
| overlap: parts, by a number | clang | run | right |  |
| overlap: parts that meet, by a number | clang | trap | right |  |
| overlap: both are read | clang | run | right |  |
| objects: two objects | clang | run | right |  |
| objects: one object, both written | clang | trap | right |  |
| objects: one object, one written | clang | trap | right |  |
| objects: one object, both read | clang | run | right |  |
| header: agrees | clang | run | right |  |
| header: const is missing | clang | mismatch | right |  |
| header: other elements | clang | mismatch | right |  |
| header: one argument less | clang | mismatch | right |  |
| header: one argument more | clang | mismatch | right |  |
| header: smaller argument | clang | mismatch | right |  |
| header: other sign | clang | mismatch | right |  |
| header: larger result | clang | mismatch | right |  |
| header: no result | clang | mismatch | right |  |
| header: no prototype | clang | mismatch | right |  |
| header: not declared | clang | mismatch | right |  |
| header: length as unsigned | clang | mismatch | right |  |
| header: a result that unit hides | clang | mismatch | right |  |
102 runs: {'right': 102, 'refused': 0, 'WRONG': 0}
