| fault | signatures that show it | pairs that show it | how |
| --- | ---: | ---: | --- |
| none | 0 | 0 |  |
| no check 1 | 62 | 166 | NOT STOPPED 166 |
| no check 2 | 41 | 73 | NOT STOPPED 73 |
| no check 3 | 73 | 266 | CRASHED 217, NOT STOPPED 49 |
| no check 4 | 33 | 178 | NOT STOPPED 178 |
| no check 5 | 46 | 181 | NOT STOPPED 181 |
| checks 2 and 3 multiply in size_t | 28 | 74 | NOT STOPPED 74 |
| check 3 allows a range that ends at 2^64 | 73 | 130 | CRASHED 100, NOT STOPPED 30 |
| check 4 looks at the first address only | 28 | 101 | NOT STOPPED 101 |
| check 4 compares writes only | 27 | 129 | NOT STOPPED 129 |
| check 4 counts ranges that touch | 31 | 152 | STOPPED 152 |
| check 4 counts empty ranges | 20 | 36 | STOPPED 36 |
| check 4 also for spans of one type | 11 | 44 | STOPPED 44 |
| check 4 exempts a span and a ref of one type | 5 | 26 | NOT STOPPED 26 |
| check 4 exempts all spans | 12 | 61 | NOT STOPPED 61 |
| check 4 also for two reads | 19 | 75 | STOPPED 75 |
| check 4 leaves out cstr | 10 | 42 | NOT STOPPED 42 |
| check 4 also for Option<V> | 7 | 40 | STOPPED 40 |
| check 5 also for empty ranges | 28 | 97 | STOPPED 97 |
| check 5 leaves out ref | 23 | 47 | NOT STOPPED 47 |
| checks 2, 3 and 5 leave out Option<V> | 15 | 29 | CRASHED 15, NOT STOPPED 14 |
| NULL is allowed when the count is 0 | 29 | 34 | NOT STOPPED 34 |
| Option: NULL with a count stops | 31 | 120 | STOPPED 120 |
| Option: NULL with a count is a Some | 31 | 151 | STOPPED 85, WRONG VALUE 66 |
| Option: a count of 0 is None | 31 | 123 | WRONG VALUE 123 |
| cstr is measured before NULL is asked | 30 | 38 | STOPPED 21, CRASHED 17 |
| cstr counts the last 0 | 30 | 309 | WRONG VALUE 293, STOPPED 16 |
| the count is in bytes | 28 | 687 | WRONG VALUE 516, WRONG MEMORY 171 |
| Option<V> is read late | 3 | 8 | WRONG VALUE 8 |
| the body starts before the checks | 50 | 1186 | WRONG MEMORY 833, STOPPED AFTER A WRITE 470, WRONG VALUE 17 |
| the diagnostic has no number | 75 | 1020 | POOR DIAGNOSTIC 1020 |
| the diagnostic names no argument | 75 | 1020 | POOR DIAGNOSTIC 1020 |
