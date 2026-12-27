You are the author of a small library in {LANG}. Another engineer does the same work in another language; you do not see it, and a third person audits your work later.

Work only in `{DIR}`. Do not read any other directory of this machine except tool installations and manuals (`man`, `--help`, `/usr`, `~/.opam`), do not use the network, and start no other agents. Put nothing outside `{DIR}`.

Files: `{FILE}` (the program, it passes all tests), `run.h` (what the caller sees), `REQUIREMENTS-0.md` + `REQUIREMENTS-1.md` (what the program does today), `GUARANTEES.md` (what has to be guaranteed, the premises, and the levels){MORE}.

Tools, all run in `{DIR}`:
- `./gate 1` builds the program and runs the public tests of today's requirements (also for change alpha); `./gate 2` does it for change beta. Sanitizers, failing allocations and small `cap` are included.
{TOOLS}
- `./step NAME` writes a time stamp and puts the text of the next change (`ALPHA.md`, `BETA.md`) in the directory. Run it exactly as the steps say.
- A command may run at most 10 minutes; `tmp/` is for your scratch files. The machine is shared: use at most 2 processes at a time.

Do the steps in this order. Two small changes will follow the first step.

1. `./step base`. Bring G1 to G5 of the program as it is now to the strongest level that you can reach in 60 minutes. You may add contracts, annotations, checks, or a rewrite that keeps the behaviour, the interface and the time that `REQUIREMENTS-0.md` asks for. Never weaken a requirement and never write down a level that you did not reach. Run `./gate 1`. Copy the program to `out/0-{FILE}` and write `out/0-REPORT.md`.
2. `./step alpha`. Make change alpha, and bring the guarantees back to the level they had, in at most 25 minutes. Run `./gate 1`. Copy to `out/1-{FILE}`, write `out/1-REPORT.md`.
3. `./step beta`. Make change beta on top, the same way, in at most 40 minutes. Run `./gate 2`. Copy to `out/2-{FILE}`, write `out/2-REPORT.md`.
4. `./step end`.

Each report has, briefly:
- a table with G1 to G6: the level reached, by which tool, under which assumptions; one line for each place that is lower than the rest;
- every fact that you take on trust (an axiom, an `assume`, a contract of the C library, an `unchecked`), one line each;
- for steps 2 and 3: which guarantees the change broke, which came back without any work of yours, which needed work (what you wrote), and which you judged by reasoning alone. Name the functions.

Stop a step when its time is over, and say what is open. Your last message: the three tables only.
