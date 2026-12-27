# Programs with several errors (cycle 18, Track T)

For [#2585](https://github.com/wakairo/NewLang_Compiler/issues/2585). 27 programs with 112 errors, 2 to 6 in each. This
directory holds the open half: 16 programs with 65 errors. Of the other half only the
SHA-256 is given (in the issue).

- `programs/NAME.nl` has the errors, `NAME.right.nl` is the right program, and `NAME.json`
  is the key: for each error the kind, the line, what is missing, the wrong and the right
  text, the lines of the repair, and in `also` the lines that fall because of the same error.
- `errors.py` holds the errors as replacements in the right programs of `base/`, and
  `errs.py` makes `programs/` from it (`python3 errs.py build .`).
- `python3 errs.py single COMPILER .` gives the answer to each error alone, and
  `python3 errs.py rounds COMPILER .` counts how often one compiles when after each run all
  that the diagnostics name is repaired. COMPILER can hold options, in quotes.
- `python3 first.py COMPILER . names` looks at the first run alone, lists the errors that it
  leaves out, and counts diagnostics that name the same error again.

Kinds: `proof` a missing check, `form` a form outside the specification, `type`, `name`,
`arity`, `owner` an array that is not released or is taken wrongly, `alias` two parameters
that can be the same place.

The right programs of `base/` were run against references in Python, in the interpreter of
`../cycle18-plain/pank.py` and as C under ASan and UBSan. The main compiler 9f7aa67a accepts
all of them. It refuses each of the 112 errors alone, at a line of the key. Seven more
candidates were thrown out because the compiler accepted them, and rightly: the check that
was taken away was not needed.

A diagnostic names an error if its main place is a line of the key; if it names none that
way, its notes are looked at. One diagnostic counts for one error only.

## When an expression may hold several operators

On 2026-12-27 it was decided (#2560) that an expression may hold more than one operator, with
the usual precedence. Then the 5 errors `two operators in one expression` (8 in both halves)
are right programs. The files stay as they are; `first.py COMPILER . precedence` leaves
these errors out, for a compiler that has the new rule.

## Lines, fixed before a prototype was run

For both halves, each on its own:

1. The first run names at least 80 % of the errors.
2. At most 10 % of the diagnostics of the first run name no error.
3. At least 80 % of the programs are accepted within 3 runs, and all within 5.
4. No program with an error is accepted, and every right program stays accepted.

These are lines for the development. The result of the cycle is measured with new programs.

## 版によって誤りでなくなる物

`matrix-1` の2番目（`row <= 1000` の確かめを外す）は、`row < side` と `side <= 1000` から `row * side` を示せる版（`f6790d66` 以後）では誤りではありません。残る確かめで積は必ず収まるので、受理が正しい答えです。その版では、公開の誤りは64個と数えます。
