# #2531: calling functions of C from Pank

`logs/` is of the candidate for main: branch `claude/project-thread-90ny58` of NewLang_Compiler, of PR 2541, from main 926f45df (`unchanged` and `exported` of 84e1a7d4, the others of 0e2f0629).
The logs of the prototype a3e7f9f0 are in b8fd1598. The rules are section 31.2 of f9053eec, `archive/cycle14/spec/spec.patch`.
The pairs to refuse and to accept are now `tests/p2531/pairs.py` of the Compiler. `logs/track-f.txt` is of `f2535/` in d7a499da.

- `oom/`: fail one allocation (`gcc-14 -shared -fPIC oom.c -o oom.so -ldl`, then `NEWLANGC=... OOM_SO=... oom.py SOURCE OPTIONS`).
- `decl/decl.py COMPILER`: declarations that differ from the C header. gcc-14 and clang must stop them (43).
- `run/run.sh COMPILER`: calls that run, two compilers, four levels, `--contracts=check|assume`, stops at an overlap and at NULL.
- `unchanged.py OLD NEW CHECKOUT`, `exported.py OLD NEW CHECKOUT EXPORTSWEEP`: the answers and the C for the `.nl` that exist. EXPORTSWEEP is `p2514/exportsweep.py` of branch `claude/project-thread-e26tky`.
- `swap/269/run.sh COMPILER UTIL-LINUX-GIT WORK`: candidate 269, the four loops of `lib/mbsalign.c`; `bound.c` compares random strings.
- `swap/zlib.sh COMPILER ZLIB-GIT WORK`: z12 `write_table` and z24 `gz_load` of zlib 1.3.2.
- `swap/today/table.nl`: z12 without calls of C.
- `logs/`: the last results.

Python 3, gcc-14, clang, meson, ninja and flex are needed for `swap/`.
