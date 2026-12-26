# #2554 証明の探索の上限（Track P、第16回）

基点 main 56c8f060、候補 e72a2447。経路は測った環境のまま（`/tmp/m/old` が基点、`/tmp/m/new` が候補、`/tmp/m/cs` が縮めた版）。

- `random_compare.py FILES`：乱数の判定と診断の比較。例は `../p2545/gen_exitmut.py` と `gen_loopfuzz.py` で作る。
- `mksmall.sh`：上限を縮めた版を作る。`small.py FILES`：縮めると受理が増える例を数える。
- `wider1.nl` から `wider3.nl`：縮めると受理が増える3本（基点を縮めても同じ3本）。
- `ask-after-contradiction.patch`：矛盾を見つけた後にも関係を探す版。増える例は0になるが、受理が18本増えるので入れていない。
- `sets.txt`：公開の20集合の判定と時間（受理と拒否を分けた数）。判定の比較は `../p2545/same.py`。
