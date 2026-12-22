# C review probes for PR #2418 at 111f215a

Track: Coordination. `ok-*` are legal programs, `bad-*` must be rejected, `left-*` are the
by-value or unloaned counterparts of an `ok-*` file that stops. `r-main.txt` is Compiler main
7b43313, `r-111f215a.txt` the candidate. Same build and flags as the c2394 baseline.
The candidate compiler was also built with ASan and UBSan and run over the same inputs
and the c2394 baseline, with no sanitizer report. These are C's inputs, not Track R's.
