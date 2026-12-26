
styles-public.jsonl: 315 programs, 111 works, judged differently: 74

| work | written with | programs | result |
| --- | --- | ---: | --- |
| heap inside | break | 6 | ok: 6 |
| heap inside | return | 6 | ok: 6 |
| heap outside | break | 18 | ok: 18 |
| heap outside | flag | 18 | ok: 18 |
| heap outside | return | 18 | ok: 18 |
| int none | break | 13 | ok: 13 |
| int none | flag | 13 | ok: 13 |
| int none | return | 13 | ok: 13 |
| intsum none | break | 13 | ok: 13 |
| intsum none | flag | 13 | ok: 13 |
| intsum none | return | 13 | refused P14-LOOP-PRECISION: 13 |
| option inside | break | 6 | ok: 6 |
| option inside | return | 6 | refused P14-LOOP-PRECISION: 6 |
| option outside | break | 18 | ok: 18 |
| option outside | flag | 18 | ok: 18 |
| option outside | return | 18 | refused P14-LOOP-PRECISION: 18 |
| plain none | break | 13 | ok: 13 |
| plain none | flag | 13 | ok: 13 |
| plain none | return | 13 | refused P14-LOOP-PRECISION: 13 |
| sum inside | break | 6 | ok: 6 |
| sum inside | return | 6 | refused P14-LOOP-PRECISION: 6 |
| sum outside | break | 18 | ok: 18 |
| sum outside | flag | 18 | ok: 18 |
| sum outside | return | 18 | refused P14-LOOP-PRECISION: 18 |

old-public.jsonl: 672 programs, 112 works, judged differently: 7

| work | written with | programs | result |
| --- | --- | ---: | --- |
| in an arm | a name | 6 | ok: 6 |
| in an arm | a name and a copy | 6 | ok: 6 |
| in an arm | kept in the other place | 6 | ok: 6 |
| in an arm | no name | 6 | ok: 6 |
| in an arm | store | 6 | ok: 6 |
| in an arm | used in the round | 6 | ok: 6 |
| in an arm, closed | a name | 11 | ok: 11 |
| in an arm, closed | a name and a copy | 11 | ok: 11 |
| in an arm, closed | kept in the other place | 11 | ok: 11 |
| in an arm, closed | no name | 11 | ok: 11 |
| in an arm, closed | store | 11 | ok: 11 |
| in an arm, closed | used in the round | 11 | ok: 11 |
| in an arm, closed, assert inside | a name | 7 | ok: 7 |
| in an arm, closed, assert inside | a name and a copy | 7 | ok: 7 |
| in an arm, closed, assert inside | kept in the other place | 7 | ok: 7 |
| in an arm, closed, assert inside | no name | 7 | ok: 7 |
| in an arm, closed, assert inside | store | 7 | ok: 7 |
| in an arm, closed, assert inside | used in the round | 7 | ok: 7 |
| in an arm, closed, nothing is read | a name | 7 | ok: 7 |
| in an arm, closed, nothing is read | a name and a copy | 7 | ok: 7 |
| in an arm, closed, nothing is read | kept in the other place | 7 | ok: 7 |
| in an arm, closed, nothing is read | no name | 7 | ok: 7 |
| in an arm, closed, nothing is read | store | 7 | ok: 7 |
| in an arm, closed, nothing is read | used in the round | 7 | ok: 7 |
| in an arm, closed, zero rounds | a name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | a name and a copy | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | kept in the other place | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | no name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | store | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | used in the round | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop | a name | 8 | ok: 8 |
| loop | a name and a copy | 8 | ok: 8 |
| loop | kept in the other place | 8 | ok: 8 |
| loop | no name | 8 | ok: 8 |
| loop | store | 8 | ok: 8 |
| loop | used in the round | 8 | ok: 8 |
| loop, closed | a name | 8 | ok: 5; refused P14-LOOP-PRECISION: 3 |
| loop, closed | a name and a copy | 8 | ok: 5; refused P14-LOOP-PRECISION: 3 |
| loop, closed | kept in the other place | 8 | ok: 8 |
| loop, closed | no name | 8 | ok: 8 |
| loop, closed | store | 8 | ok: 8 |
| loop, closed | used in the round | 8 | ok: 8 |
| loop, closed, assert inside | a name | 7 | ok: 6; refused P14-LOOP-PRECISION: 1 |
| loop, closed, assert inside | a name and a copy | 7 | ok: 6; refused P14-LOOP-PRECISION: 1 |
| loop, closed, assert inside | kept in the other place | 7 | ok: 7 |
| loop, closed, assert inside | no name | 7 | ok: 7 |
| loop, closed, assert inside | store | 7 | ok: 7 |
| loop, closed, assert inside | used in the round | 7 | ok: 7 |
| loop, closed, nothing is read | a name | 11 | ok: 9; refused P14-LOOP-PRECISION: 1; no C V1-BACKEND-UNSUPPORTED: 1 |
| loop, closed, nothing is read | a name and a copy | 11 | ok: 9; refused P14-LOOP-PRECISION: 1; no C V1-BACKEND-UNSUPPORTED: 1 |
| loop, closed, nothing is read | kept in the other place | 11 | ok: 11 |
| loop, closed, nothing is read | no name | 11 | ok: 11 |
| loop, closed, nothing is read | store | 11 | ok: 11 |
| loop, closed, nothing is read | used in the round | 11 | ok: 11 |
| loop, closed, zero rounds | a name | 8 | refused USIZE-ADDITION-PRECISION: 7; refused P14-LOOP-PRECISION: 1 |
| loop, closed, zero rounds | a name and a copy | 8 | refused USIZE-ADDITION-PRECISION: 7; refused P14-LOOP-PRECISION: 1 |
| loop, closed, zero rounds | kept in the other place | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | no name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | store | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | used in the round | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| no loop | a name | 10 | ok: 10 |
| no loop | a name and a copy | 10 | ok: 10 |
| no loop | kept in the other place | 10 | ok: 10 |
| no loop | no name | 10 | ok: 10 |
| no loop | store | 10 | ok: 10 |
| no loop | used in the round | 10 | ok: 10 |
| no loop, closed | a name | 7 | ok: 7 |
| no loop, closed | a name and a copy | 7 | ok: 7 |
| no loop, closed | kept in the other place | 7 | ok: 7 |
| no loop, closed | no name | 7 | ok: 7 |
| no loop, closed | store | 7 | ok: 7 |
| no loop, closed | used in the round | 7 | ok: 7 |
| no loop, closed, assert inside | a name | 7 | ok: 7 |
| no loop, closed, assert inside | a name and a copy | 7 | ok: 7 |
| no loop, closed, assert inside | kept in the other place | 7 | ok: 7 |
| no loop, closed, assert inside | no name | 7 | ok: 7 |
| no loop, closed, assert inside | store | 7 | ok: 7 |
| no loop, closed, assert inside | used in the round | 7 | ok: 7 |
| no loop, closed, nothing is read | a name | 7 | ok: 7 |
| no loop, closed, nothing is read | a name and a copy | 7 | ok: 7 |
| no loop, closed, nothing is read | kept in the other place | 7 | ok: 7 |
| no loop, closed, nothing is read | no name | 7 | ok: 7 |
| no loop, closed, nothing is read | store | 7 | ok: 7 |
| no loop, closed, nothing is read | used in the round | 7 | ok: 7 |

styles-hidden.jsonl: 315 programs, 111 works, judged differently: 74

| work | written with | programs | result |
| --- | --- | ---: | --- |
| heap inside | break | 6 | ok: 6 |
| heap inside | return | 6 | ok: 6 |
| heap outside | break | 18 | ok: 18 |
| heap outside | flag | 18 | ok: 18 |
| heap outside | return | 18 | ok: 18 |
| int none | break | 13 | ok: 13 |
| int none | flag | 13 | ok: 13 |
| int none | return | 13 | ok: 13 |
| intsum none | break | 13 | ok: 13 |
| intsum none | flag | 13 | ok: 13 |
| intsum none | return | 13 | refused P14-LOOP-PRECISION: 13 |
| option inside | break | 6 | ok: 6 |
| option inside | return | 6 | refused P14-LOOP-PRECISION: 6 |
| option outside | break | 18 | ok: 18 |
| option outside | flag | 18 | ok: 18 |
| option outside | return | 18 | refused P14-LOOP-PRECISION: 18 |
| plain none | break | 13 | ok: 13 |
| plain none | flag | 13 | ok: 13 |
| plain none | return | 13 | refused P14-LOOP-PRECISION: 13 |
| sum inside | break | 6 | ok: 6 |
| sum inside | return | 6 | refused P14-LOOP-PRECISION: 6 |
| sum outside | break | 18 | ok: 18 |
| sum outside | flag | 18 | ok: 18 |
| sum outside | return | 18 | refused P14-LOOP-PRECISION: 18 |

old-hidden.jsonl: 672 programs, 112 works, judged differently: 8

| work | written with | programs | result |
| --- | --- | ---: | --- |
| in an arm | a name | 10 | ok: 10 |
| in an arm | a name and a copy | 10 | ok: 10 |
| in an arm | kept in the other place | 10 | ok: 10 |
| in an arm | no name | 10 | ok: 10 |
| in an arm | store | 10 | ok: 10 |
| in an arm | used in the round | 10 | ok: 10 |
| in an arm, closed | a name | 5 | ok: 5 |
| in an arm, closed | a name and a copy | 5 | ok: 5 |
| in an arm, closed | kept in the other place | 5 | ok: 5 |
| in an arm, closed | no name | 5 | ok: 5 |
| in an arm, closed | store | 5 | ok: 5 |
| in an arm, closed | used in the round | 5 | ok: 5 |
| in an arm, closed, assert inside | a name | 9 | ok: 9 |
| in an arm, closed, assert inside | a name and a copy | 9 | ok: 9 |
| in an arm, closed, assert inside | kept in the other place | 9 | ok: 9 |
| in an arm, closed, assert inside | no name | 9 | ok: 9 |
| in an arm, closed, assert inside | store | 9 | ok: 9 |
| in an arm, closed, assert inside | used in the round | 9 | ok: 9 |
| in an arm, closed, nothing is read | a name | 9 | ok: 9 |
| in an arm, closed, nothing is read | a name and a copy | 9 | ok: 9 |
| in an arm, closed, nothing is read | kept in the other place | 9 | ok: 9 |
| in an arm, closed, nothing is read | no name | 9 | ok: 9 |
| in an arm, closed, nothing is read | store | 9 | ok: 9 |
| in an arm, closed, nothing is read | used in the round | 9 | ok: 9 |
| in an arm, closed, zero rounds | a name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | a name and a copy | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | kept in the other place | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | no name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | store | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| in an arm, closed, zero rounds | used in the round | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop | a name | 8 | ok: 8 |
| loop | a name and a copy | 8 | ok: 8 |
| loop | kept in the other place | 8 | ok: 8 |
| loop | no name | 8 | ok: 8 |
| loop | store | 8 | ok: 8 |
| loop | used in the round | 8 | ok: 8 |
| loop, closed | a name | 8 | ok: 7; refused P14-LOOP-PRECISION: 1 |
| loop, closed | a name and a copy | 8 | ok: 7; refused P14-LOOP-PRECISION: 1 |
| loop, closed | kept in the other place | 8 | ok: 8 |
| loop, closed | no name | 8 | ok: 8 |
| loop, closed | store | 8 | ok: 8 |
| loop, closed | used in the round | 8 | ok: 8 |
| loop, closed, assert inside | a name | 9 | ok: 5; refused P14-LOOP-PRECISION: 3; no C V1-BACKEND-UNSUPPORTED: 1 |
| loop, closed, assert inside | a name and a copy | 9 | ok: 5; refused P14-LOOP-PRECISION: 3; no C V1-BACKEND-UNSUPPORTED: 1 |
| loop, closed, assert inside | kept in the other place | 9 | ok: 9 |
| loop, closed, assert inside | no name | 9 | ok: 9 |
| loop, closed, assert inside | store | 9 | ok: 9 |
| loop, closed, assert inside | used in the round | 9 | ok: 9 |
| loop, closed, nothing is read | a name | 5 | refused P14-LOOP-PRECISION: 3; ok: 2 |
| loop, closed, nothing is read | a name and a copy | 5 | refused P14-LOOP-PRECISION: 3; ok: 2 |
| loop, closed, nothing is read | kept in the other place | 5 | ok: 5 |
| loop, closed, nothing is read | no name | 5 | ok: 5 |
| loop, closed, nothing is read | store | 5 | ok: 5 |
| loop, closed, nothing is read | used in the round | 5 | ok: 5 |
| loop, closed, zero rounds | a name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | a name and a copy | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | kept in the other place | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | no name | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | store | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| loop, closed, zero rounds | used in the round | 8 | refused USIZE-ADDITION-PRECISION: 8 |
| no loop | a name | 6 | ok: 6 |
| no loop | a name and a copy | 6 | ok: 6 |
| no loop | kept in the other place | 6 | ok: 6 |
| no loop | no name | 6 | ok: 6 |
| no loop | store | 6 | ok: 6 |
| no loop | used in the round | 6 | ok: 6 |
| no loop, closed | a name | 9 | ok: 9 |
| no loop, closed | a name and a copy | 9 | ok: 9 |
| no loop, closed | kept in the other place | 9 | ok: 9 |
| no loop, closed | no name | 9 | ok: 9 |
| no loop, closed | store | 9 | ok: 9 |
| no loop, closed | used in the round | 9 | ok: 9 |
| no loop, closed, assert inside | a name | 9 | ok: 9 |
| no loop, closed, assert inside | a name and a copy | 9 | ok: 9 |
| no loop, closed, assert inside | kept in the other place | 9 | ok: 9 |
| no loop, closed, assert inside | no name | 9 | ok: 9 |
| no loop, closed, assert inside | store | 9 | ok: 9 |
| no loop, closed, assert inside | used in the round | 9 | ok: 9 |
| no loop, closed, nothing is read | a name | 9 | ok: 9 |
| no loop, closed, nothing is read | a name and a copy | 9 | ok: 9 |
| no loop, closed, nothing is read | kept in the other place | 9 | ok: 9 |
| no loop, closed, nothing is read | no name | 9 | ok: 9 |
| no loop, closed, nothing is read | store | 9 | ok: 9 |
| no loop, closed, nothing is read | used in the round | 9 | ok: 9 |
