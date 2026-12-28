You write one programming task. Another AI will solve it, in a language that is not named here, and we measure how it goes. Do not guess the language, and do not make anything easier or harder for one.

Work only in `{DIR}`. Do not read any other directory of this machine except tool installations, do not use the network, and start no other agents.

# The task

{KIND}

- Describe behaviour only. In the requirements, do not use words for a way to build it: struct, pointer, array, hash table, class, stack.
- Not a copy of a public problem, format or library. Invent the names and the format.
- Every allowed input has exactly one right answer. Leave nothing to the implementation.
- A natural part of a real program. No traps on purpose.
- About 200 to 400 lines for a good solution in C.

There is one function. Everything it keeps lives within one call:

```c
int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used);
```

Input and output are bytes. `in` and `out` are never NULL, also when a length is 0, and nothing overlaps. It returns only these:

| Returned | When |
| ---: | --- |
| 0 | everything was read and is right |
| 1 | the input is broken |
| 2 | the output does not fit in `cap` |
| 3 | not enough memory |

Say which one is returned when two or more fit, and what `*used` is then. With 3, `*used` is 0. The bytes of `out` from `*used` to `cap` stay as they were before the call: say so. Nothing that was allocated is kept.

# The files, all in `{DIR}/card/`, all in English

- `0.md`: title, input format, output format, table of answers, amounts (the largest input, at most 16 MiB, and what time and memory grow with). No examples; they come from `model.py`.
- `promises.tsv`: written before any code. 5 to 10 things that a user would be hurt by if they were broken, as behaviour. Tab separated, first line `id	kind	from	to	text`; `kind` is order, state, answer, limit or match; `from` is 0 and `to` is `-`. Leave out what every program needs (bounds, leaks, overflow).
- `model.py`: Python 3, plain and slow, written from the text of `0.md` only. `stage` is always 0.

```python
def run(stage, data, cap):       # -> (returned number, output bytes). Never 3. b"" when nothing is written. 2 when the output is longer than cap
def allowed(stage, data, cap):   # True if the requirements allow this input; broken inputs with a fixed answer are allowed
def public(stage):               # (short name, input), 5 to 12 examples that the solver sees. They show each part of the format
def hidden(stage, seed, n):      # (short name, input): at least 15 written by hand for the edges, then randoms(stage, seed, n)
def randoms(stage, seed, n):     # n times ("random", input). Mostly right ones, also cut ones and ones with a changed byte. Same seed, same list
def large(stage):                # 1 to 3 of (name, small input, an input of the same kind ten times as long), small about 20 kB
```

- `solutions/0.c`: a right solution. C17, standard library only, allocation only with malloc, calloc and realloc, `#include "run.h"`. Write it from the requirements, not from the model.
- `wrong/0.NAME.c`: at least 5 versions of the solution with one likely mistake each. `hidden` must catch each of them.

`{DIR}/check` tests all of this (some minutes; it prints what fails). Different sizes of `cap` and failing allocations are added by the check. When the solution and the model differ, decide from the text of `0.md` which is right, and make the text clearer if it allowed both.

Then read `0.md` once more as someone who has nothing else: is every answer fixed by the text?

Your last message: only whether every line of `./check` is good, and what you could not do. Do not describe the task.
