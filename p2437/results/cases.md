| case | main 151ddf83 | this version |
|---|---|---|
| negative divide-next | P14-LOOP-PRECISION 2:21 | INTEGER-ARITHMETIC-PRECISION 1:93 |
| negative divide-field-next | P14-LOOP-PRECISION 6:21 | INTEGER-ARITHMETIC-PRECISION 5:133 |
| negative divide-whole-next | P14-LOOP-PRECISION 6:21 | INTEGER-ARITHMETIC-PRECISION 5:133 |
| negative divide-after | P14-LOOP-PRECISION 2:21 | INTEGER-ARITHMETIC-PRECISION 1:181 |
| negative divide-after-break | INTEGER-ARITHMETIC-PRECISION 1:228 | INTEGER-ARITHMETIC-PRECISION 1:228 |
| negative add-next | P14-LOOP-PRECISION 2:21 | INTEGER-ARITHMETIC-PRECISION 1:93 |
| negative helper-next | P14-LOOP-PRECISION 3:21 | INTEGER-ARITHMETIC-PRECISION 2:93 |
| negative helper-loop-after | P14-LOOP-PRECISION 1:49 | INTEGER-ARITHMETIC-PRECISION 2:92 |
| negative return-after | P14-LOOP-PRECISION 1:49 | INTEGER-ARITHMETIC-PRECISION 2:92 |
| negative index-next | P14-LOOP-PRECISION 2:21 | SPAN-ELEMENT-BOUNDS 2:21 |
| negative index-after | P14-LOOP-PRECISION 2:21 | SPAN-ELEMENT-BOUNDS 2:21 |
| negative index-stale-guard | SPAN-ELEMENT-BOUNDS 2:21 | SPAN-ELEMENT-BOUNDS 2:21 |
| negative index-carried-guard | SPAN-ELEMENT-BOUNDS 2:21 | SPAN-ELEMENT-BOUNDS 2:21 |
| negative element-next | P14-LOOP-PRECISION 2:21 | INTEGER-ARITHMETIC-PRECISION 1:184 |
| negative carried-field | FIELD-STALE-BASE 6:21 | INTEGER-ARITHMETIC-PRECISION 5:130 |
| negative carried-turned | FIELD-STALE-BASE 6:21 | INTEGER-ARITHMETIC-PRECISION 5:124 |
| negative payload-next | P14-ITERATION-ESCAPE 6:21 | INTEGER-ARITHMETIC-PRECISION 6:21 |
| negative payload-after | P14-ITERATION-ESCAPE 6:21 | INTEGER-ARITHMETIC-PRECISION 6:21 |
| negative payload-written | P14-LOOP-PRECISION 6:21 | INTEGER-ARITHMETIC-PRECISION 6:21 |
| negative payload-ref-same-variant | P6-OCCURRENCE-CONFLICT 5:148 | P6-OCCURRENCE-CONFLICT 5:148 |
| negative payload-ref-next | P6-OCCURRENCE-CONFLICT 5:165 | P6-OCCURRENCE-CONFLICT 5:165 |
| negative payload-ref-after | P6-OCCURRENCE-CONFLICT 5:148 | P6-OCCURRENCE-CONFLICT 5:148 |
| negative payload-ref-helper | P6-OCCURRENCE-CONFLICT 6:159 | P6-OCCURRENCE-CONFLICT 6:159 |
| negative link-next | P3-UNKNOWN-PROVENANCE 3:21 | P3-UNKNOWN-PROVENANCE 3:21 |
| negative link-next-while-alive | P3-UNKNOWN-PROVENANCE 3:21 | P3-UNKNOWN-PROVENANCE 3:21 |
| negative link-after | P14-ITERATION-ESCAPE 3:21 | P14-ITERATION-ESCAPE 3:21 |
| negative link-after-break | P14-ITERATION-ESCAPE 3:21 | P14-ITERATION-ESCAPE 3:21 |
| unsupported nested | USIZE-ADDITION-PRECISION 2:21 | P14-LOOP-NESTED 2:21 |
| unsupported carried-array | USIZE-ADDITION-PRECISION 2:21 | P14-LOOP-CARRY 2:21 |
| unsupported carried-pointer | USIZE-ADDITION-PRECISION 2:21 | P14-LOOP-CARRY 2:21 |
| positive other-field | P14-LOOP-PRECISION 6:21 | OK |
| positive same-iteration | P14-LOOP-PRECISION 2:21 | OK |
| positive carried-other-field | FIELD-STALE-BASE 6:21 | OK |
| positive nonzero-again | P14-LOOP-PRECISION 2:21 | OK |
| positive payload-again | P14-ITERATION-ESCAPE 6:21 | OK |
| positive returns-nonzero | P14-LOOP-PRECISION 1:49 | OK |
| positive payload-ref-written | P14-LOOP-PRECISION 5:100 | OK |
