# 本体を開く理由（第33回、#2596、Track P）

- `definitions.py NEWLANGC 木の根 入力の一覧`：`--audit-summaries` の `definition` の行を数える。入力は main `a674fc06` の `tests`、`examples`、`benchmarks` の `.nl` 3,037本。
- `definitions-after.txt`：その結果。受理1,652本で、理由の無い定義は0。
- `ordinary-only.patch`：古い専用の読み方（1回目）を飛ばし、一般の読み方だけにする1行。`ALLOCATED-CAPTURED-JOIN-PRECISION` の13定義のうち5本（p1507、p1517、p1529、p1535、p1539 から1本ずつ）で試し、どれも `main` は要約だけで通った。mainには入れない。
