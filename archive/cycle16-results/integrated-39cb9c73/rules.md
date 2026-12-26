| rule | right, int | wrong, int |
| --- | --- | --- |
| the ref of a read range is a read ref | accepted | P3-TYPE-MISMATCH |
| a write ref may be read by a function | accepted | P3-TYPE-MISMATCH |
| the type of the field | accepted | P7-SINGULAR-REF-PRECISION |
| a field that exists | accepted | FIELD-UNKNOWN |
| the ref ends with the loan | accepted | P8-EXIT-DEPENDENCY |
| the ref of a field ends with the loan | accepted | P8-EXIT-DEPENDENCY |
| match on an element, by value | SPAN-PARAMETER-ELEMENT | SPAN-PARAMETER-ELEMENT |
| match on the ref of an element (25.2b, 26.14) | SPAN-PARAMETER-ELEMENT | SPAN-PARAMETER-ELEMENT |
| no return out of a loan | accepted | P9-RETURN-CONTEXT |
