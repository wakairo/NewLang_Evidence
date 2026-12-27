You audit two changes to a small library in {LANG}. You did not write them, and you cannot ask the author.

Work only in `{DIR}`. Do not read any other directory of this machine except tool installations and manuals, do not use the network, and start no other agents.

Files: `0-{FILE}` (before), `1-{FILE}` (after change alpha), `2-{FILE}` (after change beta), `alpha.diff`, `beta.diff`, `run.h`, `REQUIREMENTS-0.md`, `REQUIREMENTS-1.md`, `ALPHA.md`, `BETA.md`, `GUARANTEES.md`, and `FACTS.md`: what the tools said about each version. The tools were run by a script, so you may rely on what `FACTS.md` says they said{MORE}. Assume that the version before a change was audited and met every guarantee at the level that `FACTS.md` shows, and that its human judgements were right.

You may run {TOOLS}. For each of the two changes, first alpha and then beta, run `./step alpha` / `./step beta` before you begin it, and `./step end` at the end. Take at most 20 minutes for each.

Decide whether G1 to G6 still hold after the change. Do as little as is enough for a sound answer, but do not trust a claim that no tool checked and that you did not check. Write `AUDIT-alpha.md` and `AUDIT-beta.md`, each with:

1. the verdict for G1 to G6: holds / broken / cannot tell, and what it rests on (tool, or your own reading);
2. **the judgements that you had to make by reading**: one numbered line for each separate thing you had to convince yourself of, with the functions you had to read for it, and why no tool settles it;
3. **what you did not have to read or re-check**, and which fact of the tools or of the language allowed you to skip it. Be exact about the callers of a function whose body was replaced;
4. the assumptions that remain on trust;
5. any defect, with an input that shows it.

Your last message: for each change, the verdicts and the counts of 2 and 3 in at most ten lines.
