# `choose` の共通の欄：着手前の測定（第33回、Track B、main `a674fc06`）

表と提案の本文は NewLang_Compiler #2568。ここは、その元になった入力と出力。

- `inputs/`：選択を切り出す前（`before`）と後（`after`）。`own` は `ptr`、`heap` は `HeapArray`。頭の型と2つの関数は、助言役の公開入力（`6b9fd44a` の `compiler-e1cfa160`）。
- `audit/`：上の4本の `--audit-summaries`。
- `results.txt`：`probe.py` と `old_ptr.py` の出力。左が `--check`、右が `--emit-c-library`。0は通過、3は拒否。
- 流し方：`git fetch origin 6b9fd44a13874f5654ba20592d5c6a1d2b59804d` の後、空の場所へ3つの `.py` を写し、`EVIDENCE=<このリポジトリ> python3 probe.py <newlangc>`。`old_ptr.py` も同じ。
- `follow.py`：2つの版の記録を比べ、どの根拠が続き、どれが失効したかを出す。欠けた欄は「示した」と読まない。記録の形は、頭の説明にある。
- `samples.py`：#2568 で先に固定した線を、**手で書いた記録**で試す（28通り）。`follow.py` の試しであり、コンパイラの結果ではない。
- `unchanged`（入った物の中身を書き換えていない）の欄は、Mの指摘（#2596 issuecomment-8270278460）で足した。`20c9e690` までの版は、この印なしで呼ぶ側の事実を使い、誤って「続く」と出す。
- `grounds.py`：2つの版の `--audit-summaries`（PR 2668 の `01e8092b` と、#2596 issuecomment-8271220097 の差分）だけから、関数ごとに、安全の根拠が続くかを出す。**こちらはコンパイラの本物の出力を読む。** `variants.py` は `choose` の変更11通り、`changes.txt` はその結果。
