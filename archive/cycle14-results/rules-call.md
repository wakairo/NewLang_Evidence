| rule | right | wrong |
| --- | --- | --- |
| unchecked is written | accepted | EXTERN-UNCHECKED |
| no body | accepted | EXTERN-BODY |
| the arguments have the declared type | accepted | P3-TYPE-MISMATCH |
| the number of arguments | accepted | P3-ARITY |
| the result has the declared type | accepted | P8-BODY-RESULT |
| read is not enough for write | accepted | P3-TYPE-MISMATCH |
| write is enough for read | accepted | P3-TYPE-MISMATCH |
| read object to write | accepted | P3-TYPE-MISMATCH |
| two C types are different | accepted | P3-TYPE-MISMATCH |
| no value of a C type: parameter | accepted | EXTERN-TYPE-POSITION |
| no value of a C type: field | accepted | EXTERN-TYPE-POSITION |
| no value of a C type: result | accepted | EXTERN-TYPE-POSITION |
| no value of a C type: element | accepted | EXTERN-TYPE-POSITION |
| no span of a C type | accepted | EXTERN-TYPE-POSITION |
| no Option of a C type | accepted | EXTERN-TYPE-POSITION |
| no read of a C type | accepted | EXTERN-TYPE-USE |
| no field of a C type | accepted | FIELD-UNKNOWN |
| no pointer from a C type | accepted | EXTERN-TYPE-USE |
| swap of a C type | accepted | EXTERN-TYPE-USE |
| entry: a C type needs nonnull | accepted | EXPORT-PARAMETER |
| no nonnull on a C function | accepted | P11-PARAMETER-COLON |
| no cstr on a C function | accepted | P11-PARAMETER-COLON |
| no struct by value | accepted | EXTERN-PARAMETER |
| no struct result | accepted | EXTERN-RESULT |
| no Option result | accepted | EXTERN-RESULT |
| no owner | accepted | EXTERN-PARAMETER |
| no owner as a result | accepted | EXTERN-RESULT |
| no borrowed result | accepted | EXTERN-TYPE-POSITION |
| no type parameters | accepted | P11-GENERIC-DECLARATION |
| one name, two functions | accepted | P11-DUPLICATE-FUNCTION |
| one name, C and Pank | accepted | P11-DUPLICATE-FUNCTION |
| one C function, two declarations | accepted | P11-DUPLICATE-FUNCTION |
| another C name leaves read alone | accepted | P3-TYPE-MISMATCH |
| the C name is not a name of Pank | accepted | P3-UNKNOWN-CALLEE |
| the C name is one identifier | accepted | EXTERN-DECLARATION |
| the C name is not a keyword | accepted | EXTERN-NAME |
| the C name is not main | accepted | EXTERN-NAME |
| a struct tag | accepted | EXTERN-DECLARATION |
| a tag is for types | accepted | EXTERN-DECLARATION |
| extern and type stay ordinary names | accepted | USIZE-SUBTRACTION-PRECISION |
| not in assert | accepted | ASSERT-CONDITION-PROFILE |
| the same object twice, write | accepted | EXTERN-OVERLAP |
| the same object twice, one write | accepted | EXTERN-OVERLAP |
| the same range twice | accepted | ACCEPTED |
| while it is lent | accepted | P3-REF-CONFLICT |
45 rules: 44 shown, 0 no evidence, 1 wrong ones accepted
