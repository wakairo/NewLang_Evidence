# Advisor probes at NewLang_Compiler main 27111f44 (cycle 24, open)

Inputs for the evaluation of 2026-12-29 UTC. Baseline: main a7d6f11a. Build: Release, Clang 18, frontend only, 4-core container. The scripts hold absolute paths of that container.

- **Old inputs** (`results/old-new.txt`): 15,291 `.nl`/`.pank` files of the claude/ and archive/ branches: 0 lost, 15 gained, all of them rebuilt owners in loops. Time 204 s -> 201 s.
- **Decided without the bodies of callees**: 398 of 421 right programs (331 before), 15 of the 20 large ones, 46 definitions left. In 13 of the 23 programs left the audit names a function that takes a heap array by value (`results/remaining-46.txt`). This is a check in one source, not a separate compilation.
- **Bounds in arithmetic refusals**: of R's originals 84 refusals; `+ - *` 48 of 48 show the ranges, `/ %` 0 of 36. For `/ %` the advice exists, but only with `--errors=some` (`hints/d1.nl`, `d2.nl`). The same holds for the new words on `=`, `&`, `const` (`f1`, `f3`, `f4`).
- **`--fix`**: applies only "safe" spellings. `x1.nl` (`p.a`) is fixed. A program with `let mut` or an untyped number (`x2`, `x3`, `f2`, `f6`) gives nothing, since these are "likely" fixes.
- **Rebuilt owners in loops** (`owner-loops/`, `results/owner-loops.txt`: exit codes of a7d6f11a, 27111f44, and the patch). Accepted now: a counter in any position, several continues, a rebuild in a helper, a return inside, ptr + Allocation + LifetimeDomain. Still refused: a Copy struct beside the owner (`K*`), a Copy struct as a field of the owner (`I*`), two owners (`E`, `F`, `G`), a write through the ptr in the loop that rebuilds (`P`). `H` and `J` are refused at the type.
- **`patches/copy-structs-beside-owner.patch`** (an experiment, not reviewed): two conditions that listed scalars also take Copy structs. `K*` and `I3` pass; `I` does not yet. 1,783 old inputs with loops: same verdicts and codes as main. 23,040 random changes: nothing that main accepts is refused. 1,500 more with the C of the accepted ones run under GCC 14 ASan + UBSan: 694 accepted, no sanitizer report.
- **Main's own CI**: `p2362_arithmetic_call_diagnostic.integration` fails at 27111f44 and passes at a7d6f11a, here as in [the run on main](https://github.com/wakairo/NewLang_Compiler/actions/runs/52511603646). It compares the whole diagnostic text, which #2633 made longer. The verdict on the program is the same.

## Added for the recommendations after the close of cycle 24

- `results/needs-body-by-definition.txt` (`tools/cls.py`): the 46 one by one, with why a called function has no summary. L3 and G12 list 6 definitions twice, so 40 are distinct. V07 and G07 are one program before and after a change.
- `tools/tm.py`: 657 refused inputs of R's originals. A note follows the first error in 48 by default and in 595 with `--errors=some`; 42.5 s and 67.2 s in total, and the second also looks for more errors.
- `owner-sums/` (from Track M's cycle24_m): a sum with an owner as a loop parameter gives `P3-INTERNAL` in three forms.
