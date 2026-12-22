# #2432 Track B: throwaway two-link prototype

Base: NewLang_Compiler main `e39871c649e3e5f8b8540242664f070107b38fd9`.
Nothing here was pushed to NewLang_Compiler. No result counts as reached support.

- `01-core.patch`: two-link node through CHECK and C17 (8 files, +173/-35). Applies to the base.
- `02-probes.patch`: applies on top. Switches only: `NL_PROTO_MANY=1` (up to 16 grants), `NL_PROTO_LOOP=1`
  (loop bodies and sequences), `NL_PROTO_ALL=1` (every self-referential type takes this route).
- `NL_PROTO_REPR=u` carries locators as `uintptr_t`, `p` as `void *`. Unset keeps the old grant numbers.
- `input/`: sources, made by `gen.py` (imports `gen_base.py` as `gen`). `t2_*` come from the #2417 inputs.
- `c/`: C exactly as emitted (not edited) for three inputs in both carriers.
- `control/`: HAND-MUTATED C. Shows that the harness reports use-after-free, a leak and a double free.
- `hand/expired.c`: HAND-WRITTEN C for the meaning of an expired link.
- `native.py` + `wrap.c`: GCC 13.3 and Clang 18.1.3, strict flags, all failure positions (only n / from n), allocation ledger.
- `results/status.tsv`: base, core and core+probes for each input. `results/native.txt`: native runs.
  `results/corpus.txt`: all 2365 `tests/**/*.nl`, default switches, exit/stdout/stderr equal to the base.
  `results/one-link-all.txt`: existing self-referential inputs forced through the new route.
- `results/copy-join.txt`: control for `j_*.nl`. An ordinary Copy pair changed inside the arm passes the join
  on the base too, so that stop concerns values with links only.

Build: `cmake -S . -B DIR -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF && cmake --build DIR --target newlangc`.
The scripts use the paths `/tmp/q`, `/tmp/b0` (base), `/tmp/b2` (both patches), `/tmp/p2432` (source).

Limits: Clang has no ASan/UBSan runtime here, so Clang runs use `-fsanitize-trap`. At plain `-O2`, Clang removes
the mallocs of some inputs (0 requests); the `O2` column disables that with `-fno-builtin-malloc`.
The CTest suite was not run. The compiler itself was not run under ASan.
`why.py` needs a temporary print in the emitter that is not in the patches.
