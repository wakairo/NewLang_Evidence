| features | right | CHECK | C | checked again with calls in main | run right | wrong | refused |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 26 | 26 | 26 | 26 | 42 | 42 |
| 2 | 336 | 288 | 288 | 288 | 288 | 672 | 672 |
| 3 | 3360 | 2647 | 2647 | 2642 | 2642 | 8400 | 8400 |
| all | 3724 | 2961 | 2961 | 2956 | 2956 | 9114 | 9114 |
| with arms | 1540 | 1290 | 1290 | 1288 | 1288 | 3276 | 3276 |
| with division | 1540 | 1251 | 1251 | 1246 | 1246 | 3798 | 3798 |
| with fields | 1540 | 1292 | 1292 | 1292 | 1292 | 3276 | 3276 |
| with functions | 1540 | 1345 | 1345 | 1343 | 1343 | 3276 | 3276 |
| with joins | 1540 | 1250 | 1250 | 1249 | 1249 | 3276 | 3276 |
| with loops | 1540 | 1289 | 1289 | 1284 | 1284 | 3276 | 3276 |
| with owners | 1540 | 826 | 826 | 826 | 826 | 6408 | 6408 |

stops of right programs: [('accepted', 2961), ('USIZE-SUBTRACTION-PRECISION', 409), ('SPAN-ELEMENT-BOUNDS', 354)]
no C after CHECK: []
stops with calls: [('USIZE-SUBTRACTION-PRECISION', 5)]
stops of wrong programs: [(('bound', 'USIZE-SUBTRACTION-PRECISION'), 1862), (('bound', 'SPAN-ELEMENT-BOUNDS'), 1862), (('twice', 'P3-USE-AFTER-CONSUME'), 1518), (('after', 'P3-USE-AFTER-CONSUME'), 1518), (('leak', 'P5-SCOPE-OBLIGATION'), 810), (('zero', 'USIZE-DIVISION-NONZERO'), 770), (('leak', 'USIZE-SUBTRACTION-PRECISION'), 370), (('leak', 'SPAN-ELEMENT-BOUNDS'), 360), (('twice', 'USIZE-SUBTRACTION-PRECISION'), 16), (('after', 'USIZE-SUBTRACTION-PRECISION'), 16), (('twice', 'SPAN-ELEMENT-BOUNDS'), 6), (('after', 'SPAN-ELEMENT-BOUNDS'), 6)]
runs that are not right: []
wrong programs whose right twin is accepted (only these test a rule): 6039 refused 6039
FALSE ACCEPTANCES: []
