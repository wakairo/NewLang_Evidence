| owners | right | wrong |
| --- | --- | --- |
| the pattern throws the owner away | accepted | P6-PAYLOAD-DISCARD |
| the result is not used | accepted | P5-SCOPE-OBLIGATION |
| the result is thrown away by a statement | accepted | P5-DISCARDABLE-REQUIRED |
| taken apart twice | accepted | P3-USE-AFTER-CONSUME |
| a second name | accepted | P3-USE-AFTER-CONSUME |
| returned in one arm only | accepted | P5-SCOPE-OBLIGATION |
| built without an owner | accepted | P5-SCOPE-OBLIGATION |
| built with the same owner twice | accepted | P3-USE-AFTER-CONSUME |
| the arms leave different owners | accepted | P6-AVAILABILITY-JOIN |
| released outside the match | accepted | P5-SCOPE-OBLIGATION |
| given while it is lent | accepted | P3-REF-CONFLICT |
| a range kept past the call | accepted | P8-EXIT-DEPENDENCY |
| a missing arm | accepted | P6-EXHAUSTIVENESS |
| the length of the one that came back | accepted | SPAN-ELEMENT-BOUNDS |
14: 14 shown, 0 no evidence, 0 accepted

| left out of this version | right | wrong |
| --- | --- | --- |
| a field | accepted | PRODUCT-MEMBER-TYPE |
| a borrowed match | accepted | HEAP-ARRAY-TARGET |
| replace through a reference | accepted | HEAP-ARRAY-TARGET |
| an array element | accepted | ARRAY-ELEMENT-LAYOUT |
| Result | accepted | RESULT-TYPE-PROFILE |
| a state of a loop | accepted | HEAP-ARRAY-LOOP-PARAMETER |
6: 6 shown, 0 no evidence, 0 accepted

