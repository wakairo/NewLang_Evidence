| cause | right | wrong |
| --- | --- | --- |
| G1 writer chosen by the shape | ok, C V1-BACKEND-UNSUPPORTED | USIZE-DIVISION-NONZERO |
| G1b the same, bool | ok, C V1-BACKEND-UNSUPPORTED | P3-TYPE-MISMATCH |
| G2 old value named in a loop | ok, C V1-BACKEND-UNSUPPORTED | INTEGER-ARITHMETIC-PRECISION |
| G4 a ptr to a local value, kept | ok, C V1-BACKEND-UNSUPPORTED | P3-READ-REF-REQUIRED |
| G5 a unit carried by a loop | ok, C V1-BACKEND-UNSUPPORTED | P14-CONTINUE-TYPE |
| G6 an operator after if | ok, C V1-BACKEND-UNSUPPORTED | INTEGER-ARITHMETIC-RANGE |
| R9 between usize and mN | P3-UNKNOWN-CALLEE | P3-UNKNOWN-CALLEE |
| R10 addr in a function | P3-UNKNOWN-CALLEE | P3-UNKNOWN-CALLEE |
| X1b a loop inside a loop, only left | ok, C V1-BACKEND-UNSUPPORTED | P8-BODY-RESULT |
| R1 return of a sum in a loop | P14-LOOP-PRECISION | SPAN-ELEMENT-BOUNDS |
| R2 a place that is never reached | USIZE-ADDITION-PRECISION | USIZE-ADDITION-PRECISION |
| R2b after an arm that always returns | USIZE-ADDITION-PRECISION | USIZE-ADDITION-PRECISION |
| R2c a loop of no rounds | USIZE-ADDITION-PRECISION | USIZE-ADDITION-PRECISION |
| R3 the same value, written twice | INTEGER-ARITHMETIC-PRECISION | INTEGER-ARITHMETIC-PRECISION |
| R3b the same, a conversion | INTEGER-ARITHMETIC-PRECISION | INTEGER-ARITHMETIC-PRECISION |
| R4 shift to the left | P5-EXPECTED-EXPRESSION | P5-EXPECTED-EXPRESSION |
| R5 minus of mN | P5-EXPECTED-EXPRESSION | P5-EXPECTED-EXPRESSION |
| R6 a struct inside a struct, through a ref | HEAP-LINK-ROOT-PROFILE | P3-TYPE-MISMATCH |
| A1 a name of a type | ok, C ok | ok, C ok |
| X1 a loop inside a loop | P14-LOOP-NESTED | SPAN-ELEMENT-BOUNDS |
| X2 an owner carried by a loop | HEAP-ARRAY-LOOP-PARAMETER | HEAP-ARRAY-LOOP-PARAMETER |
| X3 an owner taken out of a field | HEAP-ARRAY-EXCHANGE | HEAP-ARRAY-EXCHANGE |
| X4 a field of a field in one step | P5-EXPRESSION-UNSUPPORTED | P5-EXPRESSION-UNSUPPORTED |
| X5 two operators in one expression | USIZE-ADDITION-SOURCE-PRECISION | USIZE-ADDITION-SOURCE-PRECISION |
| R8 one of the same owner, from both arms | P13-JOIN-PRECISION | P13-JOIN-PRECISION |
