# 早い return の後の合流（P13-JOIN-PRECISION、#2596、第37回の先行、P）

候補は `candidate.bundle`（枝 `c37join`、`461212ac`、親はmain `daaf8415`）。mainには入れていない。F・Tの判定もまだ。

- `classify.py NEWLANGC SEED COUNT [L]`：Tの `makers.py` の正しい物のうち断る物を、診断、場所、文の形で分ける。断る場所が、どの実行でも最後まで行かない腕かも言う。道（`/tmp/v37/t/...`）は自分の置き場所に直す。
- `where.py`：断る所に行番号を書き出す版のコンパイラを使い、どの判定が断ったかを数える。
