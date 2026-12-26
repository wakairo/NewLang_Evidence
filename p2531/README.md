# #2531: calling functions of C from Pank (prototype)

Compiler: branch `claude/project-thread-90ny58` of NewLang_Compiler, from main fb4fdf46. Not for main.
The rules are the draft of section 31.2 (Track M, commit 4497e02, `m2531_extern_c/spec.patch`).

- `pairs.py COMPILER`: declarations and calls to refuse, and near ones to accept (66).
- `decl/decl.py COMPILER`: declarations that differ from the C header. gcc-14 and clang must stop them (43).
- `run/run.sh COMPILER`: calls that run, two compilers, four levels, `--contracts=check|assume`, stops at an overlap and at NULL.
- `unchanged.py OLD NEW CHECKOUT`, `exported.py OLD NEW CHECKOUT EXPORTSWEEP`: the answers and the C for the `.nl` that exist. EXPORTSWEEP is `p2514/exportsweep.py` of branch `claude/project-thread-e26tky`.
- `swap/269/run.sh COMPILER UTIL-LINUX-GIT WORK`: candidate 269, the four loops of `lib/mbsalign.c`; `bound.c` compares random strings.
- `swap/zlib.sh COMPILER ZLIB-GIT WORK`: z12 `write_table` and z24 `gz_load` of zlib 1.3.2.
- `swap/today/table.nl`: z12 without calls of C.
- `logs/`: the last results.

Python 3, gcc-14, clang, meson, ninja and flex are needed for `swap/`.
