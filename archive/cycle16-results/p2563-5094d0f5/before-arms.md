
p2563: 1480 programs {'right value': 1288, 'CHECK only': 192}

| what is built | right value | CHECK only |
| --- | ---: | ---: |
| struct | 248 | 48 |
| struct of one field | 248 | 48 |
| Option | 248 | 48 |
| sum | 248 | 48 |
| a number | 296 | 0 |

| inside | right value | CHECK only |
| --- | ---: | ---: |
| x | 40 | 0 |
| literal | 160 | 0 |
| conversion | 64 | 96 |
| call | 64 | 96 |
| call without argument | 160 | 0 |
| sum of two | 160 | 0 |
| field | 160 | 0 |
| read through a ref | 160 | 0 |
| block | 160 | 0 |
| if | 160 | 0 |

| where | right value | CHECK only |
| --- | ---: | ---: |
| tail | 185 | 0 |
| let | 185 | 0 |
| if arm | 153 | 32 |
| else arm | 153 | 32 |
| match arm | 153 | 32 |
| return in an arm | 153 | 32 |
| early return | 153 | 32 |
| value of break | 153 | 32 |

| x to | right value | CHECK only |
| --- | ---: | ---: |
| usize to usize | 40 | 0 |
| u8 to usize | 312 | 48 |
| u32 to usize | 312 | 48 |
| u8 to u32 | 312 | 48 |
| u32 to u64 | 312 | 48 |
