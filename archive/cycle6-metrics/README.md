# Cycle 6 metrics. Candidate 74f2214 (#2460) against main edda6c4
- boundary.*: how many nodes or allocations fit. Up to 16 linked nodes at once are native. 32 stop at P2-NODE-LIMIT, the size of the source, not the
  number of nodes. In a row, 16 are native and 64 stop (P3-RESOURCE-LIMIT for u8; for linked nodes the diagnostic says ALLOCATED-CARDINALITY-PROFILE,
  which names the wrong cause). u8 and linked nodes in one module are native in both orders and across functions. All of them stopped on main.
- if-to-match-*: p2437/tools/difftest.py (branch claude/project-thread-lhln6m), tests of main as input, retained nodes included. 570 of 941 stop after
  the rewrite on both; without the 84 retained nodes 486 of 857 on both. The 84 now stop later (AVS-DECL-PROFILE 66 before, 0 after).
