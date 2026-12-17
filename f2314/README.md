# F evidence for compiler PR 2314

Independent review of fixed HEAD `8fac7c233841a56224693917d31175d38ae95da9`, tree `59d8cb405d273613c1f50e0956d9043948f84839`, base `6de0b3990f18d2e09b18b88e9333f69d96ee4186`, and synthetic merge `10ad62d58cf5289dee9509a600456d387e85dbbb`. Initial findings were recorded before opening the PR description and tests. [Initial findings](https://github.com/wakairo/NewLang_Compiler/issues/2313#issuecomment-7806752019) · [Final findings](https://github.com/wakairo/NewLang_Compiler/issues/2313#issuecomment-7806837702)

The frontend-only Release build used GCC 14.2.0. The selected CTest run passed 17/17, including the runner for the nine frozen cases, existing pointer and swap coverage, fixed-field Change, rollback, and named-output failure injection. `ctest-selected.txt` records the test names, results, and selected stdout from that run. Command paths and working directories from the original log are held in the private archive. [Frozen case runner](https://github.com/wakairo/NewLang_Compiler/blob/8fac7c233841a56224693917d31175d38ae95da9/tests/p2311/run.py)

| Independent probe | CHECK | C17 emission | Observation |
| --- | ---: | ---: | --- |
| `ordered.nl` | 0 | 0 | Strict GCC C17 with O0/O2 returned 0. The nested Store completed before Replace captured 8, the following Read returned 9, and stdout C17 matched the named output byte for byte. |
| `lone-normal.nl` | 0 | 0 | Strict GCC C17 with O0/O2 returned 0. The sole normal arm forwarded its result and the current value 11. |
| `return-continue.nl` | 0 | 0 | Strict GCC C17 with O0/O2 returned 0 on the Return path of the loop with zero Break edges. |
| `stale.nl` | 3 | 3 | CHECK rejected division by the updated zero value. The existing named output stayed intact. |
| `outer-exit.nl` | 3 | 3 | CHECK rejected Continue past the enclosing loan boundary. The existing named output stayed intact. |
| `pure-divergence.nl` | 0 | 4 | The C17 emitter reported an implementation limit. The existing named output stayed intact. |
| `helper-read.nl` | 3 | 3 | CHECK reported the current lexical root implementation limit for the reference passed to the helper. |
| `helper-write.nl` | 0 | 4 | CHECK accepted the helper's Store. The C17 emitter reported an implementation limit. |

Pank sources and retained C17 or diagnostic outputs are byte copies. The table records executed checks from the review. The negative-probe `.c` files record empty emitted output. The archive covers the selected GCC frontend/C17 run.
