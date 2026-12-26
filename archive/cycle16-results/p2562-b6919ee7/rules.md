| rule | right, p2562 | wrong, p2562 |
| --- | --- | --- |
| the ref of a read range is a read ref | P7-SINGULAR-REF-PRECISION | P3-TYPE-MISMATCH |
| a write ref may be read by a function | P7-SINGULAR-REF-PRECISION | P7-SINGULAR-REF-PRECISION |
| the type of the field | P7-SINGULAR-REF-PRECISION | P7-SINGULAR-REF-PRECISION |
| a field that exists | P7-SINGULAR-REF-PRECISION | P7-SINGULAR-REF-PRECISION |
| the ref ends with the loan | HEAP-LINK-ROOT-PROFILE | P8-EXIT-DEPENDENCY |
| the ref of a field ends with the loan | HEAP-LINK-ROOT-PROFILE | HEAP-LINK-ROOT-PROFILE |
| match on an element, by value | SPAN-PARAMETER-ELEMENT | SPAN-PARAMETER-ELEMENT |
| match on the ref of an element (25.2b, 26.14) | SPAN-PARAMETER-ELEMENT | SPAN-PARAMETER-ELEMENT |
| no return out of a loan | accepted | P9-RETURN-CONTEXT |
