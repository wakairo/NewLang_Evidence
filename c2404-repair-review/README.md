# C review of the second #2406 and #2407 snapshots

The head receipts record exact HEAD, tree and parent. Both PRs used consumer base f3976f1e7a819fc07d6cb24a9126f1f01847b093 during review.
C compiled tracked production C with GCC 14.2, using strict C17 -O0 -Wall -Wextra -Wpedantic -Werror. GCC UBSan tested the emitted programs at O0 and O2 using the PR harnesses.
For the #2407 owned test, C linked tests/p2397/if_field_replay.c against the exact production objects other than src/main.c. The test consumed the four earlier IfField/MATCH inputs and the three added nested Return inputs.
The union receipt records a local clean git merge-tree for the two reviewed heads. The same native harnesses passed using a compiler freshly built from that combined tree. The union was not pushed to Compiler.
