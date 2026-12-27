| features | right | CHECK | C | checked again with calls in main | run right | wrong | refused |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 25 | 25 | 25 | 25 | 42 | 42 |
| 2 | 336 | 258 | 258 | 256 | 256 | 672 | 672 |
| 3 | 3360 | 2176 | 2176 | 2136 | 2136 | 8400 | 8400 |
| all | 3724 | 2459 | 2459 | 2417 | 2417 | 9114 | 9114 |
| with arms | 1540 | 1050 | 1050 | 1042 | 1042 | 3276 | 3276 |
| with division | 1540 | 1050 | 1050 | 1024 | 1024 | 3798 | 3798 |
| with fields | 1540 | 903 | 903 | 880 | 880 | 3276 | 3276 |
| with functions | 1540 | 1220 | 1220 | 1210 | 1210 | 3276 | 3276 |
| with joins | 1540 | 1061 | 1061 | 1052 | 1052 | 3276 | 3276 |
| with loops | 1540 | 1046 | 1046 | 1004 | 1004 | 3276 | 3276 |
| with owners | 1540 | 739 | 739 | 733 | 733 | 6408 | 6408 |

stops of right programs: [('accepted', 2459), ('SPAN-ELEMENT-BOUNDS', 696), ('USIZE-SUBTRACTION-PRECISION', 536), ('PROOF-SEARCH-LIMIT', 33)]
no C after CHECK: []
stops with calls: [('USIZE-SUBTRACTION-PRECISION', 38), ('SPAN-ELEMENT-BOUNDS', 4)]
stops of wrong programs: [(('bound', 'USIZE-SUBTRACTION-PRECISION'), 1861), (('bound', 'SPAN-ELEMENT-BOUNDS'), 1844), (('twice', 'P3-USE-AFTER-CONSUME'), 1442), (('after', 'P3-USE-AFTER-CONSUME'), 1442), (('zero', 'USIZE-DIVISION-NONZERO'), 770), (('leak', 'P5-SCOPE-OBLIGATION'), 733), (('leak', 'SPAN-ELEMENT-BOUNDS'), 420), (('leak', 'USIZE-SUBTRACTION-PRECISION'), 381), (('twice', 'SPAN-ELEMENT-BOUNDS'), 65), (('after', 'SPAN-ELEMENT-BOUNDS'), 65), (('twice', 'USIZE-SUBTRACTION-PRECISION'), 27), (('after', 'USIZE-SUBTRACTION-PRECISION'), 27), (('bound', 'PROOF-SEARCH-LIMIT'), 19), (('leak', 'PROOF-SEARCH-LIMIT'), 6), (('twice', 'PROOF-SEARCH-LIMIT'), 6), (('after', 'PROOF-SEARCH-LIMIT'), 6)]
runs that are not right: []
wrong programs whose right twin is accepted (only these test a rule): 5207 refused 5207
FALSE ACCEPTANCES: []
