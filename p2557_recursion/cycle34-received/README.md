# 受け取った `ptr` の持ち主（#2676、第34回、P）

直したcommitはコンパイラの `586a3c80` 。試験は `tests/p2676/owners.py` にある。ここは、その外の乱数だけ。gcc-14 をPATHに置き、 `F2665` にFの `f2665/` の場所（このリポジトリのFの枝）を入れて流す。

| ファイル | 中身 |
| --- | --- |
| `received.py SEED N NEWLANGC [OLD] [--check-only]` | 受け取った持ち主を、腕、くり返し、塊で使う乱数の本体。同じ本体を5か所に置き、ASanと確保の失敗つきで動かす。 `WRONG` は動かして誤り、 `SPLIT` は場所で答えが変わる物、 `MISMATCH` は検査とCの生成の食い違い。 `MIX=.15` で、 `LifetimeDomain` を取り違える割合を上げる |
| `wide_diff.py START N NEWLANGC...` | Fの `wide69` を、全体と関数に切り出した版で、2つのコンパイラで比べる。内部エラーと食い違いを数える |
| `reduce.py FILE NEWLANGC OUT [CODE]` | 検査は通りCの生成が止まる形（か、番号 `CODE` ）を保って、プログラムを縮める |

- 直す前（main `5b1a13b0` ）は、種 92000000 と 95000000 からの4,000ずつで、内部エラー269、食い違い3。直した後は0と0。
- 正しいのに断る物の残り：1周ごとに腕が別の持ち主を選ぶ形は #2657 。 `ptr` を受け取る再帰は `P11-RECURSIVE-ANALYSIS-PRECISION` 。
