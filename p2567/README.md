# 証明の探索の上限の試作（NewLang_Compiler #2567、第18回の準備）

試作は NewLang_Compiler の branch `claude/project-thread-rlupfl`（基点は main 9f7aa67a）。結果はissueに書いた。

- `examples/`: main 9f7aa67a が断る正しい例。`lost1.nl` と `lost2.nl` は、試作の途中で失った例（main は受理）。
- `brute.c`: 証明の部品だけの試験。小さい問題を乱数で作り、値を全部試して、「証明できた」が誤りでないかを見る。`src/linear_facts.c` を `lf.c` の名前で置いた場所を `-I` に渡して組み立てる。`./brute 種 本数`
- `deadarm.py NEWLANGC 開始 終了 [alias]`: 「来ない」と示した腕に `assert(false)` を入れて動かす。Track F の `deadrand.py`（track F の道具の `f2570/unreachable/`）が要る。`alias` は、引数どうしが重なる呼出し。
- `pad.py NEWLANGC…`: 関係の無い比較と計算を足して、答えが変わらないかを見る（`examples/mid.nl` を使う）。
- `joins.py`: 腕の合流の乱数。`same.py 元 候補 出力 集合…`: 集合の判定と時間の比較。
- `noise-5a.txt`: Track T の `cycle16-limits/noise.py` を試作に流した結果。

`.py` の中の `/tmp/w` は作業環境の場所なので、使う時に直す。
