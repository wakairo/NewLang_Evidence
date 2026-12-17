# C #2305 · baseline on the recoverable R source

This is Track C's baseline comparison after the first R result in #2303
comment 7797431113. R source bytes were recovered from public FIRST comment
7796279472 and all four compared against its manifest. The untouched R
observations remain in #2303.

The ordinary, no-option CLI is from the protected base
9af43bdada4a383ad5fa2fbf8f844f91614a3e20, tree
e89853007a9cd25586f6de2e9c5c7cbc0ce91176, on Linux GCC 14.2.0, Release,
without LLVM. CHECK ran on originals 01–04. Only the CHECK-accepted
cases proceeded to C17 emission. Generated C was kept; no native ran.
On 01 the status 3 and stderr bytes match the first reported repair-head
observation exactly. On 03 the same earlier loan diagnostic was reached;
on 02 CHECK passed and C17 admission refused; on 04 CHECK and C17 passed.
