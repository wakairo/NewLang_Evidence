| rule | allowed | refused form |
| --- | --- | --- |
| ref<read,u8> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| ref<write,u32> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| ref<read,Array<u8,4>> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| ref<write,Array<u16,2>> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| span<read,u8> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| span<write,u64> without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr span without nonnull | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on u8 | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on bool | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on Option<u8> | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on Option<span<read,u8>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on Option<span<write,u8>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| nonnull on an Option string | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<span<write,u8>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<span<read,m8>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<span<read,byte>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<span<read,i8>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<span<read,u16>> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on Option<u8> | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on u8 | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on a ref | builds | error(unsupported)[EXPORT-PARAMETER] |
| cstr on a writable span | builds | error(unsupported)[EXPORT-PARAMETER] |
| the order of the two marks | builds | error(syntax)[P11-PARAMETER-COLON] |
| a mark twice | builds | error(syntax)[P11-PARAMETER-COLON] |
| an Option of ref<read,u8> | builds | error(unsupported)[OPTION-TYPE-PROFILE] |
| an Option of ref<write,u8> | builds | error(unsupported)[OPTION-TYPE-PROFILE] |
| an Option of ref<read,Array<u8,4>> | builds | error(unsupported)[OPTION-TYPE-PROFILE] |
| a product | builds | error(unsupported)[EXPORT-PARAMETER] |
| a span of products | builds | error(unsupported)[EXPORT-PARAMETER] |
| a ref to a product | builds | error(unsupported)[EXPORT-PARAMETER] |
| an Array as a value | builds | error(unsupported)[EXPORT-PARAMETER] |
| an Array of 0 | builds | error(unsupported)[EXPORT-PARAMETER] |
| an Array of Arrays | builds | error(unsupported)[EXPORT-PARAMETER] |
| a span of Arrays | builds | error(unsupported)[EXPORT-PARAMETER] |
| a HeapArray | builds | error(unsupported)[EXPORT-PARAMETER] |
| a ptr | builds | error(unsupported)[EXPORT-PARAMETER] |
| unit as a parameter | builds | error(unsupported)[EXPORT-PARAMETER] |
| a result of Option<u8> | builds | error(unsupported)[EXPORT-RESULT] |
| a result of S | builds | error(unsupported)[EXPORT-RESULT] |
| a result of Array<u8,2> | builds | error(unsupported)[EXPORT-RESULT] |
| a span as a result | builds | error(semantic)[SPAN-TYPE-POSITION] |
| generic | builds | error(unsupported)[P11-GENERIC-DECLARATION] |
| another language | builds | error(unsupported)[EXPORT-LANGUAGE] |
| no language | builds | error(syntax)[EXPORT-DECLARATION] |
| export of a struct | builds | error(syntax)[P11-DECLARATION] |
| marks without export | builds | error(syntax)[P11-PARAMETER-COLON] |
| no exported function at all | builds | error(cli)[EXPORT-NONE] |
| the function name main | builds | error(semantic)[EXPORT-NAME] |
| the function name int | builds | error(semantic)[EXPORT-NAME] |
| the function name while | builds | error(semantic)[EXPORT-NAME] |
| the function name restrict | builds | error(semantic)[EXPORT-NAME] |
| the function name inline | builds | error(semantic)[EXPORT-NAME] |
| the function name register | builds | error(semantic)[EXPORT-NAME] |
| the function name auto | builds | error(semantic)[EXPORT-NAME] |
| the function name typedef | builds | error(semantic)[EXPORT-NAME] |
| the function name nullptr | builds | error(semantic)[EXPORT-NAME] |
| the function name constexpr | builds | error(semantic)[EXPORT-NAME] |
| the function name typeof | builds | error(semantic)[EXPORT-NAME] |
| the function name alignas | builds | error(semantic)[EXPORT-NAME] |
| the function name thread_local | builds | error(semantic)[EXPORT-NAME] |
| the function name static_assert | builds | error(semantic)[EXPORT-NAME] |
| the function name _x | builds | error(semantic)[EXPORT-NAME] |
| the function name _Bool | builds | error(semantic)[EXPORT-NAME] |
| the function name __f | builds | error(semantic)[EXPORT-NAME] |
| the function name nl_ | builds | error(semantic)[EXPORT-NAME] |
| the function name nl_scan | builds | error(semantic)[EXPORT-NAME] |
| the function name malloc | builds | error(semantic)[EXPORT-NAME] |
| the function name free | builds | error(semantic)[EXPORT-NAME] |
| the function name printf | builds | error(semantic)[EXPORT-NAME] |
| the function name strlen | builds | error(semantic)[EXPORT-NAME] |
| the function name memcpy | builds | error(semantic)[EXPORT-NAME] |
| the function name abs | builds | error(semantic)[EXPORT-NAME] |
| the function name time | builds | error(semantic)[EXPORT-NAME] |
| the function name errno | builds | error(semantic)[EXPORT-NAME] |
| the function name stdout | builds | error(semantic)[EXPORT-NAME] |
| the function name size_t | builds | error(semantic)[EXPORT-NAME] |
| the function name uint8_t | builds | error(semantic)[EXPORT-NAME] |
| the function name FILE | builds | error(semantic)[EXPORT-NAME] |
| the function name div_t | builds | error(semantic)[EXPORT-NAME] |
| the function name NULL | builds | error(semantic)[EXPORT-NAME] |
| the function name EOF | builds | error(semantic)[EXPORT-NAME] |
| the function name INT_MAX | builds | error(semantic)[EXPORT-NAME] |
| the function name isnan | builds | error(semantic)[EXPORT-NAME] |
| the function name sin | builds | error(semantic)[EXPORT-NAME] |
| the function name sinf | builds | error(semantic)[EXPORT-NAME] |
| the function name offsetof | builds | error(semantic)[EXPORT-NAME] |
| the function name va_arg | builds | error(semantic)[EXPORT-NAME] |
| the function name setjmp | builds | error(semantic)[EXPORT-NAME] |
| the function name signal | builds | error(semantic)[EXPORT-NAME] |
| the function name thrd_create | builds | error(semantic)[EXPORT-NAME] |
| the function name atomic_load | builds | error(semantic)[EXPORT-NAME] |
| the function name cexp | builds | error(semantic)[EXPORT-NAME] |
| the function name wcslen | builds | error(semantic)[EXPORT-NAME] |
| the parameter name int | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name restrict | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name default | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name volatile | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name nullptr | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name typeof | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name NULL | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name EOF | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name INT_MAX | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name errno | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name assert | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name I | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| the parameter name stdin | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| a name with _len twice | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| a name with _len twice, the other order | builds | error(semantic)[EXPORT-PARAMETER-NAME] |
| an index that nothing checks | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| an index that only a caller in Pank keeps | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| two lengths taken as equal | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| the string has no 0 | builds | error(precision)[INTEGER-ARITHMETIC-PRECISION] |
| a string is not empty | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| a value added without a check | builds | error(precision)[INTEGER-ARITHMETIC-PRECISION] |
| an index past an Array | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| a value read again after a write to the other span | builds | error(precision)[SPAN-ELEMENT-BOUNDS] |
| a ref that is kept | builds | error(unsupported)[EXPORT-RESULT] |
| a write through a read ref | builds | error(semantic)[P3-TYPE-MISMATCH] |
| an Option used as if it were Some | builds | error(semantic)[P8-BODY-RESULT] |
| export, nonnull and cstr are ordinary names | builds | |
| nonnull nonnull: a mark and a name | builds | |
| cstr cstr: a mark and a name | builds | |
| ref<mode,V> in a plain function | builds | |
| a call inside Pank has no checks at the entry | builds | |
| main is an ordinary function | builds | |

119 pairs, shown 119, ACCEPTED or crashed 0; 6 allowed forms, built 6

values, gcc-14 -O2: right
values, clang -O2: right
values, gcc-14 -O1: right
names that the library shows: right
the same input gives the same files: True
