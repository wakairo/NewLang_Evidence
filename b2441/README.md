# #2441 Track B: when a joined link can be copied and when it can be followed

Base: NewLang_Compiler main `151ddf83937110e6eea45694643f671508b76bc8`. No production change, nothing pushed there.

- `input/L1_*.nl`: one-link node, `input/L2_*.nl`: two-link node, both made by `gen41.py`. The number is the row of the
  issue's table; `p` accept, `n` reject, `c`/`x` supporting cases.
- `results/status.tsv`: main, and the throwaway #2432 patches (`../b2432/01-core.patch`, `02-probes.patch`) on this base.
  The prototype column is NOT a result of main.
- `main/M_*.nl`: joins that main already decides. `M_join_copy`, `M_join_follow_p490` and `M_ptr_same_root` are copies of
  `tests/p490/postjoin_read.nl`, `tests/p490/postjoin_reloan.nl`, `tests/p1412/T-v1-true-arm.nl`. Results: `main.txt`, `main-native.txt`.
- `results/native.txt`: the prototype positives, `../b2432/native.py`, every failure position.
- `diag-identity.patch` + `results/ids.txt`: prints the number of each heap root at its start (diagnostic build on the prototype).
  Each source is checked twice, so the list repeats.
- `hand/reuse.c` + `results/reuse.txt`: HAND-WRITTEN C. An old link followed after its address was reused.
