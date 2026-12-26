# #2545: keep the answers of the proof search (Track B, cycle 15, advice for Track P)

Base: NewLang_Compiler main `3ec29202994b3732206a35dd55a0ecbad39bdb26`. Everything here changes throwaway copies only; none of it is a candidate.
Result: https://github.com/wakairo/NewLang_Compiler/issues/2545

| file | what it is |
| --- | --- |
| `memo.py TREE` | a cache of the three searches of `src/linear_facts.c`, after `../b2534/instrument.py TREE`. Its options (life, limit, parts left out of the key, verification) are in its docstring |
| `probe.py TREE` | after `memo.py`: first a search with a small limit, then the cache |
| `run.py`, `batch.sh`, `batch2.sh` | all public sets of Track T (15,535 programs), work under `/tmp/w` |
| `table.py BASE OTHER...`, `result.txt` | times, memory, and changed verdicts and diagnostics (whole text) between two runs of `run.py` |
| `limit.sh SRC COUNT`, `limit.c`, `limit.md` | what an answer is worth when the search met its limit, on random facts |
| `differ.c`, `differ.md` | how often one part of the input alone changes the answer, on random facts |

Names in `result.txt`: L, Q, F, R are the life of the cache (one inquiry, one outermost question, one check of a body, the whole run); `64` and `256` after a letter is the smallest search that is kept (R64) or the size of the first small search (Q256, R256, R64_8M); 256K, 1M, 2M, 8M is the limit of memory; `dropN` leaves something out of the key; `trapN` trusts a `true` of `agreed` that met the small limit; `v...` verifies every hit by searching again.
`none` to `drop512` and `none2` to `vdrop4` are two batches: compare times inside a batch (4 programs at a time, 4 cores). `verify` to `drop512`, and `trap256` to `vdrop4`, partly ran beside other work, so their times say nothing. States and memory do not vary.
