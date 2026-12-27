
## a5229d62

| section | kind | clause | CHECK | C | run | the wrong one stops at |
| --- | --- | --- | --- | --- | --- | --- |
| 3.2, 3.2a | V | an exact grant is released once | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 3.2a | V | nothing is left when the grant is given back | yes | yes | yes | P5-SCOPE-OBLIGATION |
| 3.4 | V | slot and storage, there and back | yes | yes | yes | P4-SLOT-SIZE |
| 3.2b | V | two roots that point to each other | yes | yes | yes | P3-STALE-POINTER |
| 3.2c | A | HeapArray: made, used, released | yes | yes | yes | SPAN-ELEMENT-BOUNDS |
| 3.2c | A | HeapArray in a struct | yes | yes | yes | P5-SCOPE-OBLIGATION |
| 3.3, 24.1 | V | storage_len | LOCAL-LOAN-PROFILE |  |  | P3-UNKNOWN-CALLEE (form) |
| 24.1b | V | a raw byte written, then read | LOCAL-LOAN-PROFILE |  |  | LOCAL-LOAN-PROFILE |
| 24.2 | V | raw bytes copied, with overlap | LOCAL-LOAN-PROFILE |  |  | LOCAL-LOAN-PROFILE |
| 4.2, 4.7 | V | a Copy value is used two times; an owner is not | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 4.3 | V | what cannot be discarded must be ended | yes | yes | yes | P5-SCOPE-OBLIGATION |
| 4.9 | V | unit | yes | yes | yes | P3-TYPE-MISMATCH |
| 5.1, 5.2 | V | i8: + - * at the ends | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.1, 5.2 | V | i32: + - * at the ends | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.1, 5.2 | V | i64: + - * at the ends | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.1, 5.2 | V | u8: + - * at the ends | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.1, 5.2 | V | u64: + - * at the ends | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.1, 5.2 | V | usize: + - * at the ends | yes | yes | yes | USIZE-ADDITION-OVERFLOW |
| 5.1a | V | byte and u8 | yes | yes | yes | NUMERIC-CONVERSION-TYPE |
| 5.2 | V | comparisons, signed | yes | yes | yes | INTEGER-OPERAND-TYPE |
| 5.3 | V | mN: + - * == != | yes | yes | yes | INTEGER-OPERATOR-TYPE |
| 5.3 | V | mN: unary minus | yes | yes | yes | P5-EXPECTED-EXPRESSION (form) |
| 5.4 | V | signed / and %, toward zero | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 5.4 | V | the divisor is not zero | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 5.5 | V | >> | yes | yes | yes | INTEGER-SHIFT-PRECISION |
| 5.5 | V | << | yes | yes | yes | INTEGER-SHIFT-PRECISION |
| 5.6 | V | a conversion that keeps the value | yes | yes | yes | NUMERIC-CONVERSION-PRECISION |
| 5.6 | E | usize and mN | yes | yes | yes | NUMERIC-CONVERSION-PRECISION |
| 6.1, 6.2 | V | literals fit their type | yes | yes | yes | V1-U8-LITERAL-RANGE |
| 7.4 | V | && and || stop early | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 7.1 | V | the order of evaluation | yes | yes | yes | P3-TYPE-MISMATCH |
| 8.4 | V | assert gives a fact | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 8.2 | V | unchecked ref_from_ptr | UNCHECKED-SOURCE-ORIGIN |  |  | UNCHECKED-READ-MODE |
| 9.1 | V | addr | P3-UNKNOWN-CALLEE |  |  | P3-UNKNOWN-CALLEE (form) |
| 10.1 | V | ptr to ref needs the root alive | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 10.1 | V | ptr to ref needs its own domain | yes | yes | yes | ALLOCATED-DOMAIN-MISMATCH |
| 10.2, 13.8 | V | ref to ptr, and loan_read_ptr | yes | yes | yes | P3-READ-REF-REQUIRED |
| 11.1 | V | a ref does not leave its loan | yes | yes | yes | P8-EXIT-DEPENDENCY |
| 11.2 | V | two refs may write one place | yes | yes | yes | P3-TYPE-MISMATCH |
| 11.4 | V | write is weakened to read | yes | yes | yes | P3-TYPE-MISMATCH |
| 12, 13.4 | V | only the exclusive loan ends a root | yes | yes | yes | P3-TYPE-MISMATCH |
| 13.5 | V | no ref lives while the root ends | yes | yes | yes | P3-REF-CONFLICT |
| 13.5a, 34.1 | V | a write ends the old fact | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 13.5c | V | a call that writes ends the old fact | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 14.2, 27.1a | V | take gives the value and the empty slot | yes | yes | yes | P5-RESULT-ARITY |
| 14.5, 14.6 | V | a domain is moved, and ended when empty | yes | yes | yes | P3-GOVERNED-ROOTS-LIVE |
| 16.1 | V | a struct is taken apart as a whole | yes | yes | yes | P5-AGGREGATE-FIELD-COUNT |
| 16.1 | A | other names when taken apart | yes | yes | yes | P5-DUPLICATE-RECEIVER |
| 16.1, 27.1 | E | a name is bound once in its scope | yes | yes | yes | P5-DUPLICATE-BINDING |
| 16.2 | V | every field is given once | yes | yes | yes | P5-AGGREGATE-FIELD |
| 16.3.7 | V | a struct that carries the owners | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 16.4 | V | a struct in a struct, by value | yes | yes | yes | P5-FIELD-TYPE |
| 17.1 | V | r@field, two steps by names | yes | yes | yes | P3-TYPE-MISMATCH |
| 17.1 | V | a loan of one field | yes | yes | yes | FIELD-UNKNOWN-FIELD |
| 17.4 | V | replace gives the old value | yes | yes | yes | P3-TYPE-MISMATCH |
| 17.4 | V | swap, also of one place | yes | yes | yes | P3-TYPE-MISMATCH |
| 17.4 | V | store must not drop an owner | yes | yes | yes | P8-SIGNATURE-PRECISION |
| 18.1 | V | a function is found wherever it stands | yes | yes | yes | P3-ARITY |
| 18.1, 34.8 | V | a body that is never used is checked | yes | yes | compiles | INTEGER-ARITHMETIC-PRECISION |
| 18.1 | B | a recursive function | P11-RECURSIVE-ANALYSIS-PRECISION |  |  | P11-RECURSIVE-ANALYSIS-PRECISION |
| 18.1a, 18.4 | V | a ref is given openly | yes | yes | yes | P3-TYPE-MISMATCH |
| 18.1c | V | an owner is put into a place of its caller | SUM-PAYLOAD-PROFILE |  |  | SUM-PAYLOAD-PROFILE |
| 18.1d | V | a grant through a relay | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 18.1e, 27.3 | V | both arms give the same live root | yes | yes | yes | P3-USE-AFTER-CONSUME |
| 18.1e | V | one of two grants, the other one released | yes | yes | yes | P6-AVAILABILITY-JOIN |
| 18.7 | V | the caller sees the write | yes | yes | yes | INTEGER-ARITHMETIC-RANGE |
| 19.1 | V | a block is an expression with its own scope | yes | yes | yes | P3-UNKNOWN-BINDING |
| 19.1, 27.9 | V | return leaves the function | yes | yes | yes | P9-RETURN-TYPE |
| 19.2, 25.2a | V | consume_array | P5-EXPECTED-EXPRESSION |  |  | P5-EXPECTED-EXPRESSION (form) |
| 21.4a | V | a struct with a type parameter | yes | yes | yes | P3-TYPE-MISMATCH |
| 21.8 | V | the reserved names | yes | yes | yes | P10-RESERVED-NAME |
| 21.8 | V | the words of the grammar | yes | yes | compiles | P12-RESERVED-STRUCTURAL-NAME |
| 25.2b | V | an array, copied | yes | yes | yes | ARRAY-INITIALIZER-ARITY |
| 25.2b | V | an array through a function | yes | yes | yes | P3-TYPE-MISMATCH |
| 25.6 | V | an element inside the range | yes | yes | yes | SPAN-ELEMENT-BOUNDS |
| 25.2b, 26.14 | V | match on an element | SUM-BORROWED-MATCH-PROFILE |  |  | SUM-BORROWED-MATCH-PROFILE |
| 25.7 | V | subspan | yes | yes | yes | SPAN-ELEMENT-BOUNDS |
| 25.6, 25.11 | A | a span given to a function | yes | yes | yes | SPAN-ELEMENT-BOUNDS |
| 25.6a | A | copy_elements | yes | yes | yes | SPAN-COPY-LENGTH |
| 25.8 | V | a write span is weakened to read | yes | yes | yes | P3-WRITE-REF-REQUIRED |
| 25.11 | V | a span does not leave its loan | yes | yes | yes | P8-EXIT-DEPENDENCY |
| 26.1, 26.9 | V | a sum and its match | yes | yes | yes | P6-EXHAUSTIVENESS |
| 26.3 | V | a constructor of the sum itself | yes | yes | yes | P6-UNKNOWN-VARIANT |
| 26.10, 26.13 | V | Variant(_) | yes | yes | yes | OPTION-TYPE-PROFILE |
| 26.2 | V | Result | yes | yes | yes | RESULT-MATCH-CONTINUATION |
| 26.8, 26.14 | V | the payload is changed in its place | yes | yes | yes | P3-TYPE-MISMATCH |
| 26.7, 26.17 | V | the ref of a payload ends when the sum is replaced | yes | yes | yes | P6-OCCURRENCE-CONFLICT |
| 26.12, 26.26 | V | an owner in a sum | yes | yes | yes | P5-SCOPE-OBLIGATION |
| 26.26a | A | an Option of a HeapArray | yes | yes | yes | P5-SCOPE-OBLIGATION |
| 26.27 | V | a sum in a sum | yes | yes | yes | P6-PAYLOAD-TYPE |
| 26.30, 26.31 | V | return early from a match | yes | yes | yes | P9-RETURN-TYPE |
| 27.4 | V | if gives a value; its arms have one type | yes | yes | yes | P13-IF-RESULT |
| 27.4 | V | an if in the else block; no else if | yes | yes | yes | P13-IF-ELSE-BLOCK |
| 27.3 | V | an owner is used up on all ways or on none | yes | yes | yes | P6-AVAILABILITY-JOIN |
| 27.4, 34.12 | V | a place that is never reached | USIZE-ADDITION-PRECISION |  |  | USIZE-ADDITION-PRECISION |
| 27.5 to 27.7 | V | loop, continue, break | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 27.5 | V | an owner carried by a loop | P14-LOOP-CARRY |  |  | P14-LOOP-CARRY |
| 27.6 | V | the outer owner stays the same in each round | yes | yes | yes | P14-CONTINUE-AVAILABILITY |
| 27.5 | V | a loop with unit among its values | yes | NO V1-BACKEND-UNSUPPORTED |  | P14-CONTINUE-TYPE |
| 27.5 | B | a loop in a loop | P14-LOOP-NESTED |  |  | P14-LOOP-NESTED |
| 27.8 | V | a loop does not fall through | yes | yes | yes | P14-BODY-FALLTHROUGH |
| 27.9 | V | return from a loop, everything ended | P14-ZERO-NORMAL-RETURN-PRECISION |  |  | P5-SCOPE-OBLIGATION |
| 28.1 | V | a unit without main is checked | yes | not asked | not asked | P3-UNKNOWN-CALLEE |
| 28.2 | V | one name, one declaration | yes | yes | compiles | P11-DUPLICATE-FUNCTION |
| 31.1 | A | export(c) | yes | yes | compiles | EXPORT-PARAMETER |
| 31.2 | A | extern(c) | yes | yes | compiles | P3-TYPE-MISMATCH |
| 34.7 | V | the bounds go through + - * / | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 34.1 | V | one value, two names | yes | yes | yes | INTEGER-ARITHMETIC-PRECISION |
| 34.1 | V | a value read two times, nothing written between | INTEGER-ARITHMETIC-PRECISION |  |  | INTEGER-ARITHMETIC-PRECISION |

| kind | rows | CHECK | C | run | stopped by the rule | all four |
| --- | --- | --- | --- | --- | --- | --- |
| V | 97 | 85 | 84 | 84 | 93 | 83 |
| E | 2 | 2 | 2 | 2 | 2 | 2 |
| A | 8 | 8 | 8 | 8 | 8 | 8 |
| B | 2 | 0 | 0 | 0 | 2 | 0 |
