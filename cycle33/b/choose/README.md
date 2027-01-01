# `choose`：着手前と、最後の版の測定（第33回、Track B）

表と提案の本文は NewLang_Compiler #2568。ここは、その元になった入力と出力。着手前はmain `a674fc06`、最後の版はmain `5b1a13b0`。

- `inputs/`：選択を切り出す前（`before`）と後（`after`）。`own` は `ptr`、`heap` は `HeapArray`。頭の型と2つの関数は、助言役の公開入力（`6b9fd44a` の `compiler-e1cfa160`）。
- `results-start.txt`、`results-final.txt`：`probe.py` と `old_ptr.py` の出力。左が `--check`、右が `--emit-c-library`。0は通過、3は拒否。
- 流し方：`git fetch origin 6b9fd44a13874f5654ba20592d5c6a1d2b59804d` の後、空の場所へ `gen.py`、`probe.py`、`old_ptr.py` を写し、`python3 gen.py`、`EVIDENCE=<このリポジトリ> python3 probe.py <newlangc>`。`old_ptr.py` も同じ。
- `grounds.py NEWLANGC BEFORE.nl AFTER.nl`：2つの版の `--audit-summaries` だけから、関数ごとに、安全の根拠が続くかを出す。
- `variants.py NEWLANGC OUTDIR [struct|sum|ptr]`：`choose` の変更を流す。結果は `changes.txt`（struct）、`changes-sum.txt`、`changes-ptr.txt`。`ptr` は10通り（外へ書く形は、`ref` の引数が断られるので無い）。
- 手で書いた記録を比べる試作（`follow.py`、`samples.py`）と、着手前の `audit/` は消した。`8d86ff8a` にある。
