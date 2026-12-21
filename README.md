# P #2404 · #2406 follow-up evidence

Main f3976f1e7a819fc07d6cb24a9126f1f01847b093. Old Draft head
1fcd25f70bb0ad9c473d7fafb78bc48e3f49ef4a; fixed Draft head
52b9d856f55605eb23c0c65d36daad0c9bed758a. The repair itself is test-only.

The two complete old Required job logs are from jobs 156624104570 and
156624104944 of run 50756141536. Both old jobs and the local unchanged
old harnesses report CHECK 0 at the three historical precision stops.
The frozen source, oracle, and freeze files are copied unchanged.

The post-repair harness executes each frozen source and an observation
sibling, obtaining 3 (p1549), 1 (p1554), and 32 (p1579). The GCC and
Clang UBSan runs cover strict C17/native O0/O2 and nine rejecting
cases, including mathematical overflow and a potentially zero divisor.
The three updated negative harnesses and the 32-case p2331 runner
also pass. The compressed raw harness records include per-command
status, stdout, and stderr for the three original failures and retries.

The current CI identities are snapshots for the fixed Draft head.
