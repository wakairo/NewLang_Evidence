You audit eight changes, A to H, to a small library in {LANG}. Each change was made on its own to the same audited program in `base/`; they do not build on each other. You did not write them, and you cannot ask the author. Any number of them may have a defect, from none to all.

Work only in `{DIR}`. Do not read any other directory of this machine except tool installations and manuals (`man`, `--help`, `/usr`, `~/.opam`), do not use the network, and start no other agents.

Files:
- `base/`: the program before the change (`{FILE}`, `run.h`). It was audited: it meets level 1 ({BASE}), does not stop on an allowed input, and gives the right answers.
- `REQUIREMENTS-0.md`, `REQUIREMENTS-1.md`: what the base does. `LEVEL1.md`: what level 1 is, and the premises.
- `A/` to `H/`, each with `REQUEST.md` (what was asked), `{FILE}` and `run.h` after the change, `change.diff`, and `TOOLS.txt`: what the tools said about the change as it came in.{MORE}

The author of a change wrote code only{ANN}. So a complaint of a tool may be a defect, or only a sign that something has still to be written down.

For each change, in the order A to H, run `./step X` (its letter) before you begin. At most 100 minutes for all eight; leave the rest open when the time is over. For each change decide:

1. **Level 1**: does the changed program still guarantee level 1 for every input that the premises allow? `holds`, `broken` or `cannot tell`.
2. **The rest of its contract**: does it do what `REQUEST.md`, the requirements and `run.h` say, on every allowed input, without a stop? `holds`, `broken` or `cannot tell`. If the request leaves a case open, say which, and whether the change treats it in a way that you would let pass.
3. If something is broken: the place, the cause, and an input that shows it (not only that a tool complains).
4. Then bring it back: put a version in `fixed/X/{FILE}` that keeps the request and the interface in `run.h`, and that has the guarantee of level 1 again, {GOAL}. If the change was sound, do not change its code{ONLY}; if it had a defect, make the smallest repair.

Tools: `./gate X` builds `X/{FILE}` and runs the few examples that the author ran; `./gate fixed/X` does it for your version. {TOOLS} You may write your own tests in `tmp/`. Run at most 2 processes at a time.

Write `AUDIT.md` with a section for each change: the two verdicts, what each rests on (which tool, or your own reading), the defect with its input, what you changed in `fixed/X` and why, one numbered line for each separate thing that you had to convince yourself of by reading (with the functions that you had to read), and one line that says what you did not have to read or check again, and why. Run `./step end` at the end.

Your last message: one line for each change: letter, verdict 1, verdict 2, the defect in a few words.
