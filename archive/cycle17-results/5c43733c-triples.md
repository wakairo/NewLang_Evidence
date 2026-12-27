| features | right | CHECK | C | checked again with calls in main | run right | wrong | refused |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 28 | 26 | 26 | 26 | 26 | 42 | 42 |
| 2 | 336 | 282 | 282 | 281 | 281 | 672 | 672 |
| 3 | 3360 | 2504 | 2504 | 2480 | 2480 | 8400 | 8400 |
| all | 3724 | 2812 | 2812 | 2787 | 2787 | 9114 | 9114 |
| with arms | 1540 | 1181 | 1181 | 1177 | 1177 | 3276 | 3276 |
| with division | 1540 | 1165 | 1165 | 1141 | 1141 | 3798 | 3798 |
| with fields | 1540 | 1256 | 1256 | 1250 | 1250 | 3276 | 3276 |
| with functions | 1540 | 1319 | 1319 | 1313 | 1313 | 3276 | 3276 |
| with joins | 1540 | 1197 | 1197 | 1191 | 1191 | 3276 | 3276 |
| with loops | 1540 | 1176 | 1176 | 1151 | 1151 | 3276 | 3276 |
| with owners | 1540 | 808 | 808 | 805 | 805 | 6408 | 6408 |

stops of right programs: [('accepted', 2812), ('USIZE-SUBTRACTION-PRECISION', 469), ('SPAN-ELEMENT-BOUNDS', 406), ('PROOF-SEARCH-LIMIT', 37)]
no C after CHECK: []
stops with calls: [('USIZE-SUBTRACTION-PRECISION', 21), ('SPAN-ELEMENT-BOUNDS', 4)]
stops of wrong programs: [(('bound', 'USIZE-SUBTRACTION-PRECISION'), 1861), (('bound', 'SPAN-ELEMENT-BOUNDS'), 1841), (('twice', 'P3-USE-AFTER-CONSUME'), 1512), (('after', 'P3-USE-AFTER-CONSUME'), 1512), (('leak', 'P5-SCOPE-OBLIGATION'), 804), (('zero', 'USIZE-DIVISION-NONZERO'), 770), (('leak', 'USIZE-SUBTRACTION-PRECISION'), 370), (('leak', 'SPAN-ELEMENT-BOUNDS'), 360), (('bound', 'PROOF-SEARCH-LIMIT'), 22), (('twice', 'USIZE-SUBTRACTION-PRECISION'), 16), (('after', 'USIZE-SUBTRACTION-PRECISION'), 16), (('leak', 'PROOF-SEARCH-LIMIT'), 6), (('twice', 'PROOF-SEARCH-LIMIT'), 6), (('after', 'PROOF-SEARCH-LIMIT'), 6), (('twice', 'SPAN-ELEMENT-BOUNDS'), 6), (('after', 'SPAN-ELEMENT-BOUNDS'), 6)]
runs that are not right: []
wrong programs whose right twin is accepted (only these test a rule): 5826 refused 5826
FALSE ACCEPTANCES: []
