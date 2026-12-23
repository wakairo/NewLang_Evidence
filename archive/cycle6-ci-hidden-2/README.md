# Hidden faults for the minimal CI candidate (#2461 at 1b5998e9), round 2
Round 1 drew from faults that some .nl file shows. The candidate now runs every .nl file, so that draw would favour it. gen2.py (seed 770231)
picks random lines of src/ and one random change, looks at no test and no .nl result, and only requires -Wall -Wextra -Wpedantic -Werror to pass.
44 faults in one binary, switched by CHF=<number>. Order and content fixed before the first run: faults.json, SHA-256
31d0c1ae368c434f409c733b0e4a2be9ae9b523b214ca61a348cf2dd8b0ccb3c.
- c44.txt: the candidate (examples, writers, all .nl, GCC registrations): 35 detected, 9 not.
- s35.txt, full.txt: registered tests on the same faults. All 35 are also detected by Full. Of the 9, Full detects 12, 31, 32, 38 and 43.
  Not detected by any test: 11, 28, 33, 39. 39 cannot change a result (fprintf never returns 0 there); no test reaches 33.
- So 35 of the 40 faults that Full detects, and 19 of the first 20 in the fixed order (1-10, 12-21).
reach.py logs which tests reach each changed line, with every test cut after 12 s (59 cut), so that the slow tests could be limited to those.
33 was judged from that log only. The faults 11, 28, 31, 32, 38, 43, 15, 26 were run on the tests that reach them.
full2.py and full3.py print NONE for tests that end with "Subprocess aborted"; the "tests passed" line beside it is what counts (15 and 26 are detected).
Limits: GCC Debug, frontend only. Nothing here measures the ASan and UBSan part of the candidate.
