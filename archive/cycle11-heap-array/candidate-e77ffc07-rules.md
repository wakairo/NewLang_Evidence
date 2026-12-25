| rule | allowed twin | refused form |
| --- | --- | --- |
| swap two owners | runs | semantic HEAP-ARRAY-EXCHANGE |
| replace an owner | runs | semantic HEAP-ARRAY-EXCHANGE |
| store over an owner | runs | semantic HEAP-ARRAY-EXCHANGE |
| replace a field that owns | runs | semantic HEAP-ARRAY-EXCHANGE |
| replace through a function | runs | semantic HEAP-ARRAY-EXCHANGE |
| swap two products that own | runs | semantic HEAP-ARRAY-EXCHANGE |
| swap two fields that own | runs | semantic HEAP-ARRAY-EXCHANGE |
| replace a product that owns | runs | semantic HEAP-ARRAY-EXCHANGE |
| a field that owns, taken alone | runs | semantic HEAP-ARRAY-EXCHANGE |
| a ref to an owner as a parameter | runs | unsupported P2-SYNTAX-UNSUPPORTED |
| an Option of an owner | runs | unsupported PRODUCT-MEMBER-TYPE |
| an Option of a product that owns | runs | unsupported OPTION-TYPE-PROFILE |
| a parameter of a loop | runs | unsupported HEAP-ARRAY-LOOP-PARAMETER |
| an owner used twice | runs | semantic P3-USE-AFTER-CONSUME |
| a result that is dropped | runs | semantic P5-DISCARDABLE-REQUIRED |
| an owner that is dropped | runs | semantic P5-DISCARDABLE-REQUIRED |
| the count is a usize | runs | semantic SPAN-INDEX-TYPE |
| elements of ptr<u8> | runs | semantic HEAP-ARRAY-ELEMENT |
| elements of Option<u8> | runs | semantic HEAP-ARRAY-ELEMENT |
| elements of Option<ptr<u8>> | runs | unsupported REC-SELF-TARGET |
| elements of HeapArray<u8> | runs | semantic HEAP-ARRAY-ELEMENT |
| elements of LifetimeDomain | runs | semantic HEAP-ARRAY-ELEMENT |
| elements of unit | runs | semantic HEAP-ARRAY-ELEMENT |
| elements of G | CHECK unsupported PRODUCT-MEMBER-TYPE | unsupported PRODUCT-MEMBER-TYPE |
| a write through a read loan | runs | semantic P3-WRITE-REF-REQUIRED |
| release of a fixed array | runs | semantic HEAP-ARRAY-REQUIRED |

26 rules, shown 25, ACCEPTED 0
