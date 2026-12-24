# P2476 · 旧C17経路（checked C node）の撤去準備

対象は Compiler #2476。基点は main `3205cd0e`、GCC 14.2 Debug、LLVM 23.1.3。

「抑止」は、旧経路の成功出力を捨てて未対応（exit 4）として返す変更（`tools/suppress.patch`）。旧経路が無くなったときの姿を測るために使う。

## 結果

- `results/failed-suppressed-base.txt`：基点を抑止したときに落ちる30件。`suppressed-base-ctest.log.gz` が全1,710件のログ。
- `results/failed-suppressed-candidate.txt`：候補（commit `2bdaf38`）を抑止し、上の30件と新しい試験だけを流したときに落ちる29件。`suppressed-candidate-30-ctest.log.gz` がログ。
- `results/candidate-ctest-{1,2}.log.gz`：候補（`2bdaf38`、抑止なし）の全1,711件。作業環境の再起動で1回目が1,685件で止まり、残り26件を2回目に流した。`p694` はrootで走らせたための失敗、`node_initial_native` と `node_link_source` は旧い拒否の期待で、次のcommitで改めた。
- `results/unreached-after.txt`：候補を抑止したときに残る26件。
- `results/unreached-before.txt`：基点を抑止したときに、CHECKは通るがC17を失う35件。
- `results/text-changed.txt`：抑止すると文面だけが変わる12件。
- `results/sweep-suppressed.txt`：抑止した基点と候補で、追跡2,401行の判定を比べた差分。

## 道具

pathは作業環境のもの。使うときに直す。

- `sweep.py TREE A B`：追跡中の全 `.nl` を2つのcompilerへ通し、CHECK、終了コード、文面を比べる。
- `obs.py OLD NEW FILES`：スタック上のノードの例。局所値の束縛ごとの値と参照先を、旧新の生成物で比べる（GCC/Clang、O0/O2）。
- `cmp_alloc.py OLD NEW FILES`：確保する例。確保と解放の順、確保失敗を1回ずつ入れた時の動きを比べる。
- `dcmp.py` と `dump.c`：確保と解放のたびに、生きている全ノードの中身まで比べる。表現の書き方に依存しない観測。
- `camp.py LO HI`：乱数のノードのプログラムを、独立の解釈器の最終状態と比べる。Compilerの `tests/p2476/run.py` を使う。
- `remaining-26-probe.patch`：残り26件のうち14件が動くかを試した差分。**審査していない試作で、候補には入れていない。**
