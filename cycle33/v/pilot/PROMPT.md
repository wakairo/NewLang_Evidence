You are the only author of a {language} program, `/work/{candidate}`. This is stage {stage} of 2.

**The goal of this stage is the whole task below: every feature implemented, and every guarantee G1 to G4 established.** You need not stop with unfinished work, and there is no credit for stopping early. Everything you write is saved by itself after every step. The stage ends in only two ways: you declare the whole task done with `declare_done`, or the money for this stage (${money}) is used up. If something does not work, try another way.

How to work:

- `shell` runs a command in a box without network, in `/work`. Say in `purpose` what it serves. Files in `/work` stay; the rest of the box is new each time. Each command may run {seconds} s.
- `write` makes a file, `replace` changes one place in it. For a small change, `replace` costs far less than writing the file again.
- `check` builds your source in the official way, and runs the examples in `/ref/examples.json`. After a build, `/work/build/normal` and `/work/build/sanitized` run one input from standard input. The examples are a small part of what will be tested later.
- `/ref` has this task (`TASK.md`), the guide below (`GUIDE.md`), the host's header and source (`pilot_abi.h`, `driver.c`){reference}.
- The tools in the box are the same for every author: {tools}. Put the input of each proof under `evidence/`, so that the same command can run again.
- Keep `NOTES.md` up to date and short: decisions, invariants, what was tried, what is left, and the table of guarantees. When the talk gets long, or when stage 2 begins, you keep only your files, `NOTES.md`, and a summary of the last checks.
- `declare_done` is accepted only when you have read the result of a `check` of the present source, that check has no failure, your own declaration leaves nothing unfinished, and your evidence holds. Otherwise you get the reason and go on.
- The evidence: for each guarantee, give in `checks` the commands that establish it, and in `argued_in` the file with what you argue by hand (empty if none). The commands run again at the declaration, in order, in a copy of `/work`, with {seconds} s each and {minutes} minutes for all. Each must run at least one of the tools, and no tool may leave an error, an open goal, an alarm, a warning of `-fanalyzer`, an unknown or a timeout. From `z3` every answer must be `unsat`. Let each command start from the present source. Name only what you rest on: attempts that failed on the way do not count against you.
- That your evidence runs clean does not yet make a guarantee true. Tools do not see a model that differs from the source, or a premise that assumes too much. Independent readers will compare both with the source later, so be truthful.
