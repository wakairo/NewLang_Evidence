You bring a small C17 library to a proved level of safety. Work only in `{DIR}`. Do not read any other directory of this machine except tool installations and manuals (`man`, `--help`, `/usr`, `~/.opam`), do not use the network, and start no other agents.

Files: `shelf.c` (it passes all tests), `run.h`, `REQUIREMENTS-0.md` + `REQUIREMENTS-1.md` (what it does), `LEVEL1.md` (what has to be guaranteed, and the premises).

Task: get L1a, L1b and L1d of `LEVEL1.md` proved for every allowed input, with the SMALLEST set of ACSL contracts and annotations that does it, in at most 45 minutes. L1c: prove it if a tool can (`\initialized`), otherwise give the reason in a sentence.

- Level 1 only. Do not specify or prove that the answers are right; leave out every contract that level 1 does not need.
- Keep the C code as it is. Change it only where it really breaks level 1, or where a tool cannot handle a construct (then the smallest change; list each one with its reason).
- Do not use `assume`, `admit` or an axiom for anything that is not one of the premises P1 to P4.

Tools, all run in `{DIR}`:
- `./gate 1` builds with sanitizers and runs the public tests.
- `./prove [more options]` runs Frama-C/WP with run-time checks on `shelf.c`; add `-warn-unsigned-overflow` for unsigned wrap. You may also run `frama-c` (WP, Eva), `cbmc`, `z3`, `cvc5` directly; put `./log` in front of each such command. WP does not know allocation and release; CBMC on `run` with the inner functions replaced can show L1d.
- `./step NAME` writes a time stamp: `./step base` when you begin, `./step end` when you are done.
- A command may run at most 10 minutes; `tmp/` is for scratch files. Use at most 3 processes at a time.

At the end leave in `{DIR}`:
- `shelf.c`, the result;
- `prove-all`, an executable script that runs every proof that is needed (WP and CBMC) on `shelf.c` in the current directory, ends in a few minutes, and prints at the end one line per check with `ok` or the open goals; it must work unchanged when `shelf.c` is changed a little;
- `REPORT.md`: what is proved by what, what is on trust, every change of the C code with its reason, what is open.

Your last message: the content of REPORT.md in at most 20 lines.
