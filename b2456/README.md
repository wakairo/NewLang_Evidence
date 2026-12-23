# #2456 Track B: a throwaway join for links

Base: NewLang_Compiler main `edda6c4ccd44c9b7a31e8a0c7f5be98003921ce6`. NOT for adoption. No production change.

- `01-base-2432-rebased.patch`: the #2432 prototype on this base. `02-join.patch`: the join, applied after it.
  Build with `-DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_C_COMPILER=gcc-14`; run with `NL_PROTO_REPR=u`.
  `NL_PROTO_NAIVE=1` turns on the mutant that carries an arm's own numbers across the join.
- `pairs/` (made by `gen56.py`): number = row of the issue's table; `p` accept, `n` reject, `c` copy or overwrite only,
  `q`/`x` limits. Final `T`/`F` = which arm runs. `results/status.tsv`: main, prototype, mutant.
- `results/native.txt`: `native.py`, every accepted pair, GCC 14.2 and Clang 18, every failure position.
- `fuzz56.py COMPILER N SEED [native]`: random programs against an oracle that enumerates every path.
  `fuzz.txt` and `fuzz-mutant.txt`: N=5000 SEED=200000. `fuzz-native.txt`: N=1500 SEED=300000.
  Each IF is independent in the oracle; `cap` = more than 4096 paths, not judged. Values are asserted on the success path.
- `loops.py`, `loop/`, `results/loop.txt`: links and loops (b2456b = before the join patch, b2456p = after).
- Paths inside the scripts are those of the original machine (/tmp/s, /tmp/b2456p).
