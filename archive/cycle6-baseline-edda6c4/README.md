# Cycle 6 baseline on main edda6c4ccd44c9b7a31e8a0c7f5be98003921ce6 (GCC 14.2.0)

`python3 gen.py COMPILER native` writes one doubly linked list program (insert, read through the links, take a node out, release) in 26
node shapes, and 7 programs about freed or misused nodes. Every positive runs with every n-th allocation failure and every failure
from the n-th, and compares the values, the requests and the order of the releases.

- Fixed before stage B of #2429 was implemented. The author (C) knew the diagnostics of main and the advice in #2136, not a design.
- result.txt: 0 of 26 positives are accepted. All 7 others stop at the declaration, so none reaches its intended check.
  Even one link with one `u8` stops, when the payload is read through a node that has a link.
- misc/swap-u8.nl: `swap` of two local `u8` passes CHECK and stops in C17 (V1-BACKEND-UNSUPPORTED). No allocation is involved.
- misc/r1.nl, misc/r4.nl: the public reductions R1 and R4 of #2416.
