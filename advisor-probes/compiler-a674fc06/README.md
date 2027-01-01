# Advisor probes at NewLang_Compiler main a674fc06 (after cycle 32)

Release build, GCC 14, frontend only. Not reviewed by Track F.

- `results.txt`, `old-probes-rerun.txt`: the sources of `../compiler-e1cfa160` and of `compiler-e3295614`, old column = e3295614, new column = a674fc06. Same outcome as at e1cfa160: run-time choice then something before the close, `ptr` 1 of 9, `HeapArray` 9 of 9.
- `audit-summary-counts.tsv`: `--audit-summaries` on 1,000 `.nl` files drawn at random from `tests` and `examples` (`audit-inputs.txt`), 4 s limit each. Lines `C|answered|skipped` are call events: 3,362 in all, 255 answered by the summary, 247 not answered with a named reason, 2,860 not answered and `skipped` is null, so the output does not say why. Events can repeat one call in the source.
