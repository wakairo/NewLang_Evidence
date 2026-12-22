# #2424 Track B: read-only audit inputs

Inputs, tools and results for [NewLang_Compiler #2424](https://github.com/wakairo/NewLang_Compiler/issues/2424).
Compiler: main `7cc4d3f2156668a320f11f762e6dfc30f62ef6c6`, unmodified, built with GCC 13.3.0,
`-DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release`.
No independent R input or oracle was read. No compiler source was changed.

| Path | Content |
| --- | --- |
| `probes.py`, `probes-out/`, `probes-result.txt` | Generated programs that vary link count, allocation count, payload, operation, signature and order |
| `rewrite.py` | Applies one rewrite at a time to an existing program and compares CHECK, C17 and the emitted C |
| `recursive-one-link.txt`, `recursive-three-link.txt` | The input lists: 500 and 16 existing sources of the compiler repository |
| `rewrite-*-link.tsv`, `rewrite-*-link-summary.txt` | Per-program results and totals |
| `function-two-variants.nl` | One ordinary function called with None and with Some (native, both values asserted) |

```
python3 -I probes.py NEWLANGC COMPILER_REPO
python3 -I rewrite.py NEWLANGC COMPILER_REPO recursive-one-link.txt
```

Limits: allocation failure was not exercised, and natives were not run except where stated in the Issue. Equal emitted C is used as the evidence for equal values. The rewriter works on
tokens. One `P5-EXPECTED-ITEM-END` is the rewriter's own fault: `tests/p1420/Alias.nl` names a function
`unchecked`, and the rename also changed the operator of the same spelling.
