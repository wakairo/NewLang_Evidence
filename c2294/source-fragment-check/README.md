# C reproduction of the public source-fragment CHECK regression

This is a focused C coordination run using the published [81-byte input](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760012640) and the repository's public parser and semantic CHECK interfaces in a new context. P had already reported the same comparison. This is separate from the independent R inputs and counts. No compiler production files were edited or full CI replaced.

- Protected main `f96baf5c2dbcf46b3e9054b17964c3a0e2c7b0c6`: parse 0, CHECK 0, an owned u8 result. The input to the conversion is the known usize value 42. Selected existing CTest 8/8.
- Draft `2f8d7b42f031a53c4a35e9a1e4725fa9ba98e9b4`: parse 0, CHECK 1, P3-UNKNOWN-CALLEE at 4:5–4:7, unfilled artifact slot and unchanged public context. Selected existing CTest 8/8.
- Draft `1ef69eb8121d84598259ac2558100bd60c1b3b8b`: parse 0, CHECK 0, an owned u8 result; the conversion input remains known usize 42. Selected CTest 15/15, including p5_integer_conversion.unit.
- The archived preflight failures were command-name validation once and PATH resolution twice, before compilation. The same verified launcher then used a PATH with Debian tools ahead of the CMake environment's Python alias. GCC 14.2.0, CMake 3.31.10, Python 3.13, Release, LLVM disabled. Each compiler pin was fetched over HTTPS into its own fresh C-only tmpfs run and its commit/tree verified.

The result files retain original probe stdout/stderr and exit status, launcher raw logs and status, and the public reproduction input and harness. Probe exit 0 means the check observed the expected result for the pin, including expected rejection. The SHA-256 of the input is `c0eed061835c5c1a693ebd4de9bf197018b93ebd038368fdecf656b384100699`.

To reproduce, use the [pinned launcher](https://github.com/wakairo/NewLang_Evidence/tree/41d8ffa89ad18ae608dcb00950badcfdc02e9c71/t2231) and an owned, executable scratch filesystem checked for capacity. Invoke `sh run.sh baseline COMMIT TREE accept INPUTS`, `sh run.sh draft COMMIT TREE reject INPUTS`, or `sh run-repair.sh repair COMMIT TREE accept INPUTS` through fresh-run.py with an approved toolchain on PATH. `INPUTS` is the archive directory containing the probe and fixture.
