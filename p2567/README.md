# 証明の探索の上限の試作（NewLang_Compiler #2567、第18回の準備）

試作は NewLang_Compiler の branch `claude/project-thread-rlupfl`（基点は main 9f7aa67a）。結果はissueに書いた。

- `examples/`: main 9f7aa67a が断る正しい例。`lost1.nl` と `lost2.nl` は、試作の途中で失った例（main は受理）。
- `brute.c`: 証明の部品だけの試験。小さい問題を乱数で作り、値を全部試して、「証明できた」が誤りでないかを見る。`src/linear_facts.c` を `lf.c` の名前で置いた場所を `-I` に渡して組み立てる。`./brute 種 本数`。`f6790d66` まで用。その後は `nl_linear_*` の最後の引数（`NULL`）が無く、同じ確かめは compiler の `tests/p2545/answers_test.c` にある。
- `deadarm.py NEWLANGC 開始 終了 [alias]`: 「来ない」と示した腕に `assert(false)` を入れて動かす。Track F の `deadrand.py`（track F の道具の `f2570/unreachable/`）が要る。`alias` は、引数どうしが重なる呼出し。
- `pad.py NEWLANGC…`: 関係の無い比較と計算を足して、答えが変わらないかを見る（`examples/mid.nl` を使う）。
- `joins.py`: 腕の合流の乱数。`same.py 元 候補 出力 集合…`: 集合の判定と時間の比較。
- `loopsum.py NEWLANGC 種 本数 [比べる元]`: くり返しの合計、符号付きの和と差、割り算の後の掛け算を乱数で作り、小さい型で値を全部試して、誤受理と失う受理を数える。
- `signedquot.py NEWLANGC [比べる元]`: 符号付きの割り算の後の掛け算を、決まった1,296通りの書き方で調べる。
- `emitloop.py`: 受理した物をCにして動かす。`callref.py`: 定義は通るのに呼出しで断られる物を調べる。
- `noise-5a.txt`: Track T の `cycle16-limits/noise.py` を試作に流した結果。

`.py` の中の `/tmp/w` は作業環境の場所なので、使う時に直す。
