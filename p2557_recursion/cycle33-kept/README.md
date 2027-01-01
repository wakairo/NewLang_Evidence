# #2670: an iteration that trusts the entry's contents of a place

- `example.nl`: main `042598b1` accepts it, and it is wrong in the third iteration.
- `pairs.py COMPILER`: shifted pairs (flat, struct, sum, array; loop parameters or places). Columns: delay, wrong, form, way, source, type, exit, code.
- `kinds.py COMPILER...`: bool, number, sum, array, struct; loop, nested loop, after a loop. A wrong one (1) must never say ok.
- `long.py COMPILER`: delays 1 to 60, with the time.
- `prototype.patch`: the change on PR 2672 (c093db16).
- `rnd70.py COMPILER SEED COUNT`: random chains, judged by running them in Python. WRONG must be empty.
- `probe70.py`: of the programs listed in /tmp/p/lost.txt, each place that every iteration provably leaves alone must still be known. Set the compiler and the paths at its top.

The scripts write to `/tmp/sp` (make it first).
