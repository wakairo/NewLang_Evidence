# p2429 — #2429 段階A（複数の確保、loopの中の確保）

- 基準: main `6eb45536020b3d93cd18de361227b57c2a517622`。環境: GCC 14.2.0、`-DNEWLANG_FRONTEND_ONLY=ON`、Debug。
- `baseline/`: 同じ意味で、数・Domain・解放の順・場所だけが違う65組。`before.txt`=変更前（#2447のHEAD `a60ed08e`）、`after.txt`=変更後。`neg.py` と `negatives.txt` は壊した例。
  `python3 gen.py NEWLANGC OUTDIR`
- `scale.txt`: 検査時間。列は、例、終了コード、秒、Cの大きさ。末尾の32のnodeは `P2-NODE-LIMIT`。
- `tools/bulk.py TESTDIR BIN START N [more]`: 試験 `tests/p2429` の生成器と評価器で正しい例を大量に調べる。`tools/allocfuzz.py BIN START N DIR neg`: 責任を1つ壊した例を作る。どちらも結果は `fuzz.txt`。`ashrink.py` は例を小さくする（allocfuzzと同じ場所で実行）。
- `tools/heap_facts.py`、`guards.py`、`carry.py`: 誤った受理を狙った手書きの例の生成器。名前が `BAD` の例は拒否、`ok` の例は受理が期待。
  - `ok2`（配列の値を条件で調べ、読み直して使う）、`ok9`（片方の腕で `return` した後に条件を使う）、`okidx` は安全側の拒否。`ok2` は確保がなくても同じ。
- `dead-arm-continue.nl`: 確保と関係のない、mainにもある安全側の拒否。
- `stage-b/`: 段階B（ノードの形を固定しない）。
