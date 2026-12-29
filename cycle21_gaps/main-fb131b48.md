| I | 17.1, 26.14 | read a field of a struct payload in a borrowed match | accepted |
| I | 17.1, 26.14 | write it | accepted |
| I | 13.8, E4 | lend a bool local | accepted |
| I | 13.8, E4 | lend a byte local | accepted |
| I | 16.3.7, 17.1 | read a Copy field of a struct that has an owner | accepted |
| I | 16.3.7, 17.1 | lend that field | accepted |
| I | 13.8, 17.1 | lend the whole struct, use that field | accepted |
| I | 8.2 | unchecked ref_from_ptr in a function that is given the ptr | accepted |
| I | 8.2, 27.5 | walk a list with it | accepted |
| I | 27.9 | end the owners that came in, and return, in a loop | accepted |
| I | 27.5, 34.9 | take the carried struct apart and build it again | P14-LOOP-CARRY |
| I | 27.5 | carry unit in a loop | accepted |
| I | 13.8 | lend a LifetimeDomain that governs nothing | accepted |
| I | 13.8, 17.4, 25.9 | read a whole fixed Array through a ref | accepted |
| I | 13.8, 17.4 | write a ptr local | P8-SIGNATURE-PRECISION |
| I | 18.1c, 26.12 | a sum that carries the owner of a live root, by value | SUM-PAYLOAD-PROFILE |
| I | 18.1c | the example of 18.1c | SUM-PAYLOAD-PROFILE |
| S | 19.2, 25.2a | consume_array | P5-EXPECTED-EXPRESSION |
| D | 25.9, 27.5 | the same with a span and a loop | accepted |
| L | 25.11 (A2) | write an element of a span parameter, read it again | USIZE-SUBTRACTION-PRECISION |
| L | 3.2c (A4) | the same in a HeapArray | USIZE-SUBTRACTION-PRECISION |
| D | 34.12 | the same in a fixed Array | accepted |
| L | 27.5, 34.9 | end the carried Domain, carry a new one | P14-LOOP-PRECISION |
| L | 27.4 | choose one of two refs | P7-SINGULAR-REF-PRECISION |
| D | 34.7, 34.9 (A18) | the count of rounds that skip ahead | accepted |
| D | 27.9, 34.8 | the smaller one, given by return | accepted |
| D | 34.7 | MIN / -1 taken out by one test | accepted |
| D | 17.4 | swap(m, m) in a function | accepted |
