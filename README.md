# P #2404 · #2407 follow-up evidence

Base f3976f1e7a819fc07d6cb24a9126f1f01847b093. Draft V1
3a4858c14c99f0a976f69c36e90cb3a2a3480741. Repair HEAD
0320b46aae37204a154e92813f595b2c5e80da2c. The original P evidence
is at 95dc7bc46ed689bee6aa2069777e60a829928bcd. C published the two
original review inputs and observer at b099a9e360a563b329bbf317d4095212a27bb39f.

V1 passed CHECK, C17 and strict native. The public observer found
the two canonical Return projections plus an extra arm in the replay
with no projection into the restored parent set. The sealing check
alone rejects all three nested forms, exposing the stale receipt.
The repair leaves the replay exits local to CHECK and admits the
two canonical Return projections once each. The permanent owned
regression observes exact values 61 and 73 and the collection size.

The three nested IF/MATCH inputs produce 61 or 73 with no write, or
return the displaced 23 with exactly one update to 99 and sibling 27.
The two-normal MATCH begins both trials at 23 and selects return/current
23/33 or 41/37, preserving sibling 27. The unreleased allocation
reaches P5-SCOPE-OBLIGATION with stdout empty and no named output change.

GCC Release ran 23 focused CTests. The first run passed 21 and stopped
two native harnesses for lack of inodes. P2175 passed an isolated retry.
P990 passed following a second cleanup and isolated rerun. The raw
failures and passes are separate. The four new native inputs also
pass strict Clang UBSan O0/O2. Hosted runs cover the broader matrix.
