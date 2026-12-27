| program | should | newlangc |
| --- | --- | --- |
| domains: one is chosen, the other ended | right | accepted, runs right |
| domains: the other one is not ended | wrong | P6-AVAILABILITY-JOIN |
| domains: the chosen one is not ended | wrong | P5-SCOPE-OBLIGATION |
| domains: an old name is ended too | wrong | P3-USE-AFTER-CONSUME |
| domains: the chosen one ended in its arm | wrong | P3-USE-AFTER-CONSUME |
| domains: a root is made in the chosen one | right | accepted, runs right |
| domains: ended while its root lives | wrong | P3-GOVERNED-ROOTS-LIVE |
| domains: a live root under a, b chosen in one arm | wrong | P3-GOVERNED-ROOTS-LIVE |
| structs with live roots: one chosen, the other ended | right | accepted, runs right |
| structs: the content is read, no fact used | right | accepted, runs right |
| structs: the content of x is assumed | wrong | INTEGER-ARITHMETIC-RANGE |
| structs: the old pointer of x is read | wrong | P3-STALE-POINTER |
| structs: the old pointer of x is ended | wrong | P3-STALE-POINTER |
| structs: the other one is not ended | wrong | P6-AVAILABILITY-JOIN |
| allocations crossed: a of x with the storage of y | wrong | P6-AVAILABILITY-JOIN |
| allocations: both kept, given back in the other order | wrong | P6-AVAILABILITY-JOIN |
| the storage of one, chosen, given back with a1 | wrong | P4-ALLOCATION-MISMATCH |
| domains: one is chosen, the other ended (by a function) | right | accepted, runs right |
| domains: the chosen one is not ended (by a function) | wrong | P5-SCOPE-OBLIGATION |
| domains: an old name is ended too (by a function) | wrong | P3-USE-AFTER-CONSUME |
| domains: a root is made in the chosen one (by a function) | right | accepted, runs right |
| domains: ended while its root lives (by a function) | wrong | P3-GOVERNED-ROOTS-LIVE |
| domains: a live root under a, b chosen in one arm (by a function) | wrong | P3-GOVERNED-ROOTS-LIVE |
