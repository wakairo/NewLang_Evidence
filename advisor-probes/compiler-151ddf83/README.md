# Advisor probes at NewLang_Compiler main 151ddf83

Inputs for the 2026-12-23 (JST) evaluation after PRs #2436 and #2438.
Build: frontend-only Release. `run.sh COMPILER FILE` prints the first stopping
layer or the native exit status (gcc C17, `-O2 -Wall -Wextra -Werror -pedantic`).

- `s*`, `t01`-`t04`: unsafe definitions, uncalled or called only with safe
  values. All must be rejected, and all are.
- `g*`, `t05`-`t11`, `u*`: ordinary programs. `g02` and `g04` use expression
  forms outside the selected source; `t06` and `t07` are the split versions.
- `scale/fF_D.nl`: D levels of functions, each calling the next level F times.
- `results.txt`: these inputs at e39871c and 151ddf83.
- `results-previous-inputs.txt`: the inputs of `compiler-e39871c` (Evidence
  commit 4bd7365) and `compiler-7cc4d3f` (5f52fca) at 151ddf83.

Allocation failure paths, sanitizers and Clang were not run.
