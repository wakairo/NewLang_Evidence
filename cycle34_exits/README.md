第34回 P本線（#2657）の道具。

- `exits.py COMPILER...`（`--run` で実行も）: 同じ文章を `HeapArray` の持ち主と `ptr` の持ち主で流す113形。Tの `archive/cycle33-sets/rewrite.py` の前置きを使う。
- `nest.py SEED N COMPILER...`: 乱数の木。葉は持ち主をそのまま渡す、終える、作る、または空。`OPS=1` で、腕の中で変える、組み直す、作り直す、Domainを取り替える形と、直和の引数を足す。`BRK=1` は break、`BRK=2` は break と return を混ぜる。`RUN=1` で確保の失敗つきの実行まで比べる。
- `n.sh SEED N`: `OPS=1` で3通りを全部流す。
- `carry.py SEED N COMPILER`: `continue` が仮引数の持ち主を、そのまま渡す、変える、入れ替える、作り直す、終える形の乱数。答えは、持ち主を数に替えた同じプログラムと比べる（`RUN=1`）。`MORE=1` で、関数の中のくり返し、仮引数、続けて2つ、入れ子。`one.py SEED...` は1本を書き出す。
- `sharedloop.py COMPILER FROM N`: 同じ外側のDomainの持ち主 `{ ptr, Allocation }` の版。関数の中と外、くり返しと木。負例は、残す、2度終える、前の `ptr`、別のDomain。`06c94376` で正しい510本の値が一致、負例349本を断る。
- `chosen_lost.py`（`K=版`）: Fの `f2665/chosen.py` の全部で、mainから失う受理と誤受理を見る。`{ ptr, Allocation }` の包み2つを `if` でそのまま選ぶ形の後退は、これだけが見つけた。
- `sets.sh COMPILER OUT`: 固定の集合をまとめて流す。

落とし穴: どの道具も `gcc` が14以上であること（`PATH` の先頭に置く）。古いと生成Cが `#error` で止まり、値の比較だけが落ちる。中のパスは作業環境のまま。

## 部品を別々に受け取る関数（2027-01-02）

- `PARTS=1 python3 sharedparts.py CAND FROM N`: `sharedloop.py` に、`ptr` と `Allocation` を別々に、または包みで受け取り、`{ ptr, Allocation, LifetimeDomain }` を返す関数を足した物。正しい値は、持ち主を数に替えた同じ文から取る。
- `python3 parts_neg.py CAND...`: 部品を混ぜた呼出し、腕ごとに違う組を仮定する関数、別のDomain。`<<<` が期待と違う所。「uncalled」の3行は、呼ばれない定義がmainでも通る（呼べば断る）ので、`<<<` が出てよい。
- `parts-4b816c07.patch`: 候補 `084493ed` に足す直し。前は正しい300本中72本を断り、足すと0。
- `returns-779b2e77.patch`: その上に足す2つ目の直し。早い `return` で、Domainを自分で持たない持ち主を渡す形（Tの `received.py` の one の行、return の列）。
