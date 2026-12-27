| features | right | CHECK | C | checked again with calls in main | run right | wrong | refused |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 | 9 | 9 | 9 | 9 | 21 | 21 |
| 2 | 84 | 30 | 30 | 30 | 30 | 168 | 168 |
| 3 | 420 | 68 | 68 | 68 | 68 | 1047 | 1047 |
| all | 518 | 107 | 107 | 107 | 107 | 1236 | 1236 |
| with arms | 206 | 64 | 64 | 64 | 64 | 356 | 356 |
| with division | 206 | 52 | 52 | 52 | 52 | 572 | 572 |
| with fields | 206 | 34 | 34 | 34 | 34 | 430 | 430 |
| with functions | 206 | 0 | 0 | 0 | 0 | 427 | 427 |
| with joins | 206 | 34 | 34 | 34 | 34 | 430 | 430 |
| with loops | 206 | 25 | 25 | 25 | 25 | 427 | 427 |
| with owners | 206 | 64 | 64 | 64 | 64 | 856 | 856 |

stops of right programs: [('SPAN-ELEMENT-BOUNDS', 219), ('USIZE-SUBTRACTION-PRECISION', 192), ('accepted', 107)]
no C after CHECK: []
stops with calls: []
stops of wrong programs: [(('bound', 'USIZE-SUBTRACTION-PRECISION'), 256), (('zero', 'USIZE-DIVISION-NONZERO'), 206), (('bound', 'SPAN-ELEMENT-BOUNDS'), 156), (('leak', 'SPAN-ELEMENT-BOUNDS'), 78), (('twice', 'SPAN-ELEMENT-BOUNDS'), 78), (('after', 'SPAN-ELEMENT-BOUNDS'), 78), (('leak', 'P5-SCOPE-OBLIGATION'), 64), (('twice', 'P3-USE-AFTER-CONSUME'), 64), (('after', 'P3-USE-AFTER-CONSUME'), 64), (('leak', 'USIZE-SUBTRACTION-PRECISION'), 64), (('twice', 'USIZE-SUBTRACTION-PRECISION'), 64), (('after', 'USIZE-SUBTRACTION-PRECISION'), 64)]
runs that are not right: []
wrong programs whose right twin is accepted (only these test a rule): 326 refused 326
FALSE ACCEPTANCES: []
