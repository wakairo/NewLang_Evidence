| rule | right | wrong |
| --- | --- | --- |
| return while it is lent | accepted | P9-RETURN-CONTEXT |
| the result has the declared type | accepted | P9-RETURN-TYPE |
| a match on the result knows both variants | accepted | P6-UNKNOWN-VARIANT |
| every round returns: nothing after the loop is reached with the owner gone | accepted | P3-USE-AFTER-CONSUME |
| what the returning edge changed does not reach the next round | accepted | USIZE-DIVISION-NONZERO |
