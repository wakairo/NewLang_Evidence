# `choose` の共通の欄：着手前の測定（第33回、Track B、main `a674fc06`）

表と提案の本文は NewLang_Compiler #2568。ここは、その元になった入力と出力。

- `inputs/`：選択を切り出す前（`before`）と後（`after`）。`own` は `ptr`、`heap` は `HeapArray`。頭の型と2つの関数は、助言役の公開入力（`6b9fd44a` の `compiler-e1cfa160`）。
- `audit/`：上の4本の `--audit-summaries`。
- `results.txt`：`probe.py` と `old_ptr.py` の出力。左が `--check`、右が `--emit-c-library`。0は通過、3は拒否。
- 流し方：`git fetch origin 6b9fd44a13874f5654ba20592d5c6a1d2b59804d` の後、空の場所へ3つの `.py` を写し、`EVIDENCE=<このリポジトリ> python3 probe.py <newlangc>`。`old_ptr.py` も同じ。
