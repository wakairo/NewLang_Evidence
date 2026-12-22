# C baseline for #2394 at Compiler main 7b43313

Track: Coordination. Public paired inputs used to fix the #2394 acceptance conditions.
Build: frontend-only Debug, GCC 13.3.0 (Ubuntu 24.04). Emitted C17 was compiled with
`-std=c17 -Wall -Wextra -Werror -pedantic` at O0 and O2 and run. `results.txt` records the
CHECK exit, C17 exit, native exits and first diagnostic. Native execution observed the
allocation success path only; allocation failure paths were not run.

`q-*.nl` and `resource-*.nl` probe resources closed on both exits. They are C's own inputs,
not the independent R #2409 Q1 source, which stays with its author.
