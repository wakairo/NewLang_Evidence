# #2558: why the programs that carry owners in a sum take 3 times as long to check (Track B, cycle 16)

Base: NewLang_Compiler main `56c8f0607c5c0cd19a53a72749c784f874a6c010`. Throwaway copies only.

- `groups.txt` (`cmp.py`): the public sets by group, medians of time, bodies, copies. Needs `run.py` of `../b2545` with the source kept in each row (`src`).
- `w16.py`: 393 accepted programs of the set of cycle 14 that carry owners in a user sum: as they are, with a Copy struct in the place of `HeapArray` (`proxy.py` of Track T), with an empty `main`, and with parts of the seal left out.
- `what-if.patch`: what `NLW=1..3` leaves out of the seal. WHAT-IF only: it removes a safety check, so it is an upper bound and no proposal.
- `median.nl`: the program with the median time.

The counters come from `../b2534/instrument.py`; the parts of it that no longer fit the changed `linear_facts.c` were skipped, so the counts of proof searches are missing here.
