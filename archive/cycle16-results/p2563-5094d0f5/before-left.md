| cause | no C | C | CHECK refuses |
| --- | ---: | ---: | ---: |
| D3 main of another type | 4 | 0 | 0 |
| G1 | 0 | 23 | 0 |
| G1, an unused u32 is not enough | 0 | 8 | 0 |
| G2 | 0 | 6 | 0 |
| G4 a ptr to a local value, kept | 6 | 0 | 0 |
| G5 unit carried by a loop | 1 | 0 | 0 |
| LiveTail | 41 | 0 | 0 |
| LiveTail, and G2 once it is a struct of the program | 11 | 0 | 0 |
| X1 a loop inside a loop | 1 | 0 | 0 |
