# Right programs written in the ordinary way (cycle 18, Track T)

For [#2585](https://github.com/wakairo/NewLang_Compiler/issues/2585). 16 programs, 3,262 lines, written from the
specification alone and then frozen before a compiler saw them. They are for the
development, not for a pass line. The writer has worked with this compiler before, so they
are not an independent measurement. This directory holds the open half (8 programs); of the
other half only the SHA-256 is given.

- `NAME.nl` with its reference `NAME.py`. `json.nl` has 273 lines and `sheet.nl` 693.
- `pank.py` is an interpreter for the forms used here. It was written from the specification,
  stops at every broken condition (range, bounds, division, types, use after release, leaks),
  and refuses forms outside the specification. It does not judge what must be provable.
- `check.py NAME.nl...` compares the interpreter with the references, `noalloc.py` lets each
  allocation fail once, and `measure.py COMPILER DIR` runs CHECK and the C under ASan and UBSan.
- `byfn.py COMPILER NAME.nl...` checks each function alone with the functions that it calls,
  so that one refusal does not hide the next.
- `again/` holds the programs in which the writer had made a mistake, repaired. The frozen
  ones stay as they were.
- `small/` holds the smallest right programs for the refusals that were found.
