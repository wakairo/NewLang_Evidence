第34回 P本線（#2657）の道具。

- `exits.py COMPILER...`（`--run` で実行も）: 同じ文章を `HeapArray` の持ち主と `ptr` の持ち主で流す113形。Tの `archive/cycle33-sets/rewrite.py` の前置きを使う。
- `nest.py SEED N COMPILER...`: 乱数の木。葉は持ち主をそのまま渡す、終える、作る、または空。`OPS=1` で、腕の中で変える、組み直す、作り直す、Domainを取り替える形と、直和の引数を足す。`BRK=1` は break、`BRK=2` は break と return を混ぜる。`RUN=1` で確保の失敗つきの実行まで比べる。
- `n.sh SEED N`: `OPS=1` で3通りを全部流す。
