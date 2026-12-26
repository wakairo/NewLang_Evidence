# #2534: what makes the check slow (Track B, cycle 14)

Base: NewLang_Compiler main `926f45dffc333e8a8ce471e6db63f09934456b0b`. The compiler itself was not changed: every number comes from a throwaway copy that counts its work.
Result: https://github.com/wakairo/NewLang_Compiler/issues/2534

| file | what it is |
| --- | --- |
| `instrument.py TREE` | puts the counters into a copy of the compiler |
| `axes.py NEWLANGC`, `axes.md` | programs that grow along one axis, and their counts |
| `prefix.py NEWLANGC PROGRAM.nl`, `prefix.md` | the first k calls of `main`, with and without its asserts |
| `bafc7859e977.nl`, `07e0f5f90768.nl`, `59b10ce71ec7.nl` | slow programs of the public sets (Track T): two accepted, one refused (sealing) |
| `run.py`, `ana.py`, `ana2.py`, `result-all.txt` | all 13,499 programs of the 14 public sets, and the summary |
| `wrap.sh`, `sum25.py` | the counting compiler inside `tests/p2525` |
| `owners.py`, `owners-*.md` | owners carried by a sum × paths × unrelated facts, on the candidate of #2533 (PR 2541, `50f36df8`) |
| `costs.py`, `costs-*.txt` | the shapes of Track P (`p2533/cost.py`, branch claude/project-thread-31rtar, expected in `/tmp/w/p2533`), to 32 sums |
| `compare.py`, `compare.txt` | verdicts and times of all public sets, main against the candidate |
| `ci.py`, `ci.md` | per-test times of the two full runs of main (fb4fdf46 and 926f45df) |

Build: `cmake -S TREE -B B -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_C_FLAGS="-Wno-error -Wno-pedantic"`, then target `newlangc`.
`run.py`, `ana*.py`, `sum25.py` and `wrap.sh` expect the work under `/tmp/w`.

Environment of the counting copy: `NLM=1` counts; `NLM=2` also finds searches with the same input; `NLM_OUT=FILE` gets one line of JSON.
WHAT-IF only, not proposals as they stand: `NLM=3` reuses the answer of a search with the same input (it compares a 64-bit hash, so a real change must compare the input itself); `NLM_LIMIT=n` lowers the limit of one search.

Limits: made-up programs, one machine (4 cores, x86-64), times vary by some percent. Track T's private sets were not opened.

`*-wide.*` is a WHAT-IF copy: the limit of 64 saved arms in one function (`save_arm`, `check->artifact->arm_count == 64`) is raised to 4,096, because 32 sums cannot be measured under it. `*-cand.*` is the candidate as it stands.
