# cycle34-sets: the fixed sets of cycle 34 (Track T, NewLang_Compiler #2678)

Fixed on 2027-01-01, before any candidate. gcc 14 first in PATH. `OLD` = main `5b1a13b0` (cycle 34's start).

| file | what | programs |
| --- | --- | --- |
| `regress.py` | the owner's two reports | 17 |
| `exits.py` | one way leaves (return, break, continue), the other goes on; six spellings of one meaning | right 4,754, control 2,377, wrong 312 |
| `arms.py` | §18.1e: every edge hands on one complete package, whatever its arm did to it | right 2,781, wrong 952 |
| `mix.py` | random programs: an owner goes through 1 to 4 choices, one after another; `PLAIN=1` takes the choices out and shows that the texts are right | any number |
| `outer.py` | owners that are not alone: a Domain with other roots, a package of two roots, a link inside (§18.1e, §34.9) | right 224, wrong 53 |
| `changes.py` | pairs before / after for the assurance record (#2677), with what must not "continue" | 244 pairs: 162 fixed before any candidate, 82 (names with `.2.`) added after Track F's findings on the first version |
| `told.py` | definitions told by summaries alone, and bodies opened | any directory |
| `auditsame.py` | what `--audit-summaries` says, two versions, for a change of the words only | any directory |
| `judge.sh` | one command: all of these, then the fixed sets of cycle 33 and the five points | |

`exits.py`, `arms.py`: runtime and constant conditions are apart; loops are not compared with `HeapArray`, which no loop carries, but with the control that owns nothing. A wrong program has to be refused for its real reason; refused as not handled is counted apart.
`changes.py --check` proves what the pairs say (accepted or not, same answers or not) with the compiler; `--write DIR` writes the pairs; `--judge` reads the answers of a tool; `--dummies` shows four simple tools that the set tells apart.
`changes_b.py NEWLANGC ASSURANCE.py`: runs the pairs through Track B's tool; `results/b-SHA/` its answers. On 2027-01-01 22:3x JST, after the first judgement, one expected premise was taken out (the pair where the `assert` itself is gone).
`results/5b1a13b0/`: what main says. `exits.tsv.gz` and `arms.tsv.gz` are the baselines read when OLD is left out.
`given.py NEW SEED COUNT [OLD] [--run K]`: functions that receive an owner or its parts and use them in an arm or a loop (#2676); wrong ones of seven kinds. `index.py`: an index against the length of a span.
`whole.py run NEWLANGC SETS CORPUS OUT.tsv`, `whole.py diff OLD.tsv NEW.tsv`: 43,224 programs once per version (5 minutes): verdict, diagnosis, C text, seconds, memory. `cut -f1-9` of its table is what `../cycle21-sets/five.py compare` reads. Measure again one by one whatever lies above 1.2x.
`asan.py ASAN-NEWLANGC [SHARE]`: the new sets through a compiler built with ASan and UBSan; the candidate `7af13199` read outside a buffer in 9 programs that every other set passed.
`received.py NEW [OLD] [--run]`: a function that receives two `{ptr, Allocation}` whose LifetimeDomain lies outside and chooses inside. With the Domain by value one goes back (the promised case); `ref` and `two` give both back in order (a package of two roots, outside the least). It found 54 programs that `da1e9a7d` and `06c94376` accept but cannot turn into C.
`results/aa4d6516/`: the main line of cycle 34 (PR 2683) in all sets; `c33-*` are the sets of cycle 33, `whole.*` the 43,224 programs (main: `results/5b1a13b0/whole.tsv.gz`).
`heavy.py OLD NEW SETS CORPUS`: the programs `whole.py` leaves out; counts only.
`results/480e3daa/`: the last candidate of PR 2683 in all sets (`9b8853e2` has the same source); `always-*` are of the build that uses summaries everywhere.
