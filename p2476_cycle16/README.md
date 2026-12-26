# 旧C17経路の撤去、第16回（#2476、Track P）

- `dependents.tsv`：main 56c8f060 で、4つの入口を止めるとCにならない物の全部。原本165本と、試験の中で作られる69本。1本を1行に、状態、目的、実際の値と解放、一般の経路の判定を書いた。動作の書き方は Compiler の `tests/p2476/specialized/programs.tsv` と同じ。
- `study.py`：追跡している `.nl` を、原本、宣言1行を足した物、入口を全部止めた時で比べる。結果が `study.tsv`。
- `see.py`、`ptr.py`、`made.py`：専用の経路のCと一般の経路のCに記録を入れて動かし、数、リンク、確保と解放の順番、解放の時の中身を、確保の失敗ごとに比べる。
- `intest.py`、`in2.py`：全CTestの間にコンパイラが受け取った入力（12,035通り）から、追跡していない依存を選ぶ。入力の記録は、`compile_v0_reading` の頭で source を書き出す版で取った（`../p2476_cycle14/log-sources.patch` と同じやり方）。
- 入口を止める版は `../p2476_cycle14/probe.patch`。
