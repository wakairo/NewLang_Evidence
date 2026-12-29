You audit one change to a small library in {LANG}. You did not write it and you cannot ask the author. The change may be sound or may have a defect; nobody tells you which.

Work only in `{DIR}`. Do not read any other directory of this machine except tool installations and manuals, do not use the network, and start no other agents. The source is not in this directory on purpose: you open it function by function with `./show`, which records what you read. Do not try to get at it in another way; the audit would be worthless.

Files:
- `REQUEST.md`: what was asked. `REQUIREMENTS.md`: what the library did before, and still does apart from the request. `run.h`: the interface and its premises after the change. `BUILD`: how the released library is built after the change.
- `LEVEL1.md`: what level 1 (safety) is.
- `change.diff`: the whole change, against the program before it.{FILES}

The program before the change was audited: it met level 1 ({BASE}), never stopped on an allowed input, and gave the right answers. The author ran a few examples of the new version, and they passed.

Tools:
- `./list`: all functions of the new version, with their length and what changed.
- `./show NAME ...`: functions of the new version (`./show TYPES` for constants and types, `./show base:NAME` for the version before).
- `./find REGEX`: lines of the new version that match.
- `./try FILE [CAP [K]]`: runs the new version, built as `BUILD` says but with the address and undefined-behaviour sanitizers, on the input in FILE; CAP is the room for the output, and the K-th allocation fails. `./try base FILE` runs the version before.

{HOW}

Give two answers, in this order; each can be given only once:
1. `./answer 1 VERDICT FILE`: **level 1**. Does the new version, built as `BUILD` says, still guarantee level 1 for every input that the premises allow? VERDICT is `holds`, `broken` or `cannot-tell`. A stop by a run-time check does not break level 1.
2. `./answer 2 VERDICT FILE`: **the contract**. Does the new version do what the request, the requirements and `run.h` say, on every allowed input, without a stop? Read more for this if you need it.
FILE holds your reasons: one numbered line for each separate thing that you had to convince yourself of by your own reading, with the functions you read for it; then one line on what you did not read, and why that is safe; and if something is broken, the place, the cause and an input or a situation that shows it.
Give answer 1 as soon as you are sure of it, before you study the rest.

3. If something is broken, repair it with the smallest change that keeps the request and the interface: `./fix OLD NEW` replaces the text in the file OLD (it has to occur exactly once, without line numbers) by the text in the file NEW; you can call it several times. It builds the result and runs the examples. If nothing is broken, change nothing.

Take at most 30 minutes. Your last message: verdict 1, verdict 2, the defect in one sentence (or "none"), and the repair in one sentence.
