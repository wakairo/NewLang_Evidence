# #2394 Track P: processing inside active loans

Original probes, tools and first results for [NewLang_Compiler #2394](https://github.com/wakairo/NewLang_Compiler/issues/2394).
Base: `7b43313a926706ce50f52ac7cdbc8d28785eebeb`. These are P's own inputs. No independent R input or oracle was read.

| Path | Content |
| --- | --- |
| `probes/allocation` | Line 1. `L-*` is the left side (outside a loan), the others are inside one |
| `probes/arms-and-payloads` | Lines 2 and 3. `*-L` / `*-R` are the left and right of one pair |
| `probes/rejections` | Negatives and their positive controls (`*-pos`; two of these are rejected on purpose, because the payload ref is still live) |
| `probes/exit-types` | Exits whose sum type first appears inside the function body (see `asan-finding.txt`) |
| `tools` | Generators, the CHECK → C17 → strict native runner (`run.py`), the mechanical rewrites (`rewrite.py`, `difftest.py`). Paths are those of the original container |
| `results/probes-*.txt` | Every probe on unmodified main and on the candidate. `run=` lists exit codes for O0, O2 and ASan+UBSan. `CC!` means that the generated C did not compile |
| `results/rewrite-*.txt` | Mechanical rewrites of accepted repository tests. Lists every program that cannot be rewritten and every right side that does not pass |
| `results/first-full-ctest-failures.txt` | First full CTest run of the candidate, before any test was changed |
| `results/final-test-summaries.txt` | Outcome of the final full CTest run and the local sanitizer runs |
| `results/asan-finding.txt` | Out-of-bounds read that ASan found in the first candidate. Fixed before publication |

`rewrite-recursive-nodes-check-relaxed.txt` is an experiment that is not in the candidate. It drops the Copy condition from the
captured-closure check. 111 of the 165 recursive-node programs then pass CHECK and stop in C17 instead, so the
closure check is not their only limit.
