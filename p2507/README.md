# `HeapArray` の道具（#2507、第11回）

実装と試験は Compiler の `tests/p2507/`。Track T の集合は `track-t-memo` の `archive/cycle11-heap-array/`、Track F の反例は #2508。

- `heapfuzz.py`：確保、関数、`if`、`return`、`struct`、書込みと解放を混ぜた乱数。Pythonの評価器が、二重の解放、漏れ、範囲外と答えを決める。`python3 heapfuzz.py newlangc 最初の種 件数`。`--native` は受理した例をASan/UBSanで動かして答えも比べる。`--save DIR` は問題の例を残す。`show 種` でソースを出す。
- `mutants.py`：守りを1つずつ外した版。手元の場所（`R`、`T`、`B`）を書き換えて使う。版ごとに `tests/p2507` の2本と乱数1,200件（種500000から）を流す。同時に2つ動かさない。
- `arms.py`：1つの持ち主を持ち続ける、解放する、包む、失う、の16通りの腕を2つずつ、6つの合流（`if`、`match`、`loop`、両方の腕の `return` 3種）で総当たりする（1,536件。合流の後で早く抜ける形も含む）。`python3 arms.py newlangc`。
- `loops.py`：`loop` の関係と `HeapArray` の境目の、正しい形と1か所壊した形の8対。`python3 loops.py newlangc`。
- `pick.py`：確保を選ぶ関数（#2506）と `HeapArray` を同時に使う6対。受理した例はASan/UBSanで動かす。1本目を含む版だけで通る。
- `fields.py`：`t@used` を直接読んだ後に、貸出、呼出し、移動で変えた形の5対。
- `pairsweep.py`：`pairsweep.py A B 木`。既存の `.nl` と、その最後の式を `return` に変えた版で、2つのコンパイラの結果を比べる（約1分）。
- `oom_preload.c`、`oom.py`：コンパイラの確保を1つずつ失敗させる。`gcc -shared -fPIC -O1 -w oom_preload.c -o p.so`、`OOM_SO=$PWD/p.so python3 oom.py newlangc 例.nl 上限の点数`。
- `sweep.py`：既存の `.nl` 全部で、2つのコンパイラの終了コード、C、診断が同じかを見る（場所を書き換えて使う）。
- `speed_heap.nl`、`speed_bench.c`：Cの `calloc`、`(ptr,len)`、`struct` へ1バイトずつ足す形との比較。`newlangc speed_heap.nl > heap.c` の後、`speed_bench.c` を作る。**長さと書く値は `volatile` から読む。** 定数にすると、GCCが判定を消して差が見えない（最初の測定はこれで1.00と出た。実行時の長さでは2〜3倍だった）。

Track Tの `measure6.py` は、`ASAN_OPTIONS=allocator_may_return_null=1` で動かす。付けないと、大きすぎる確保の6対がASan自身に止められる。
