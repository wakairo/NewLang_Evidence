# p2524: 検査を通った関数を契約どおり使えるようにする（PR 2530）

基点は main `fb4fdf46`。`b0` はmainのコンパイラ、`b` は候補。

- `table.py NEWLANGC [-v]`: 22の単位と、コマンドの組の表。契約が区別しない違いで、判定が変わらないかを見る。
- `expsweep.py NEWLANGC TREE`: 既存の `.nl` の関数を公開した時に、`--check` の判定が変わる単位を数える。main 139、候補 0。`EXPORT-NAME` の5は正当な差。
- `pairsweep.py b0 b TREE`: 既存の `.nl` と、最後の式を `return` に変えた版で、判定、診断、生成Cを比べる。受理が減ったものは0。
- `gapfuzz.py SEED COUNT NEWLANGC...`: 要素を入れ替え、書き、移す関数の乱数。定義が通ったら、長さ0〜3の範囲で呼び、値を解釈器と比べる。340個（1,360回の呼出し）で、呼出しが断られたもの0、違う値0。mainは、同じ種の60個で、呼出しの約2割（33/144）を断る。
- `conv.sh`、`conv2.sh NEWLANGC oct2.txt`: `byte` と `u8` の変換の組合せ（書き込み用の空の場所で動かす）。
- `j.py`、`i.sh`、`i2.sh NEWLANGC`: 関係から証明する変換と、配列の `struct` の要素への書込み。
- `diagnostics/`: 誤りの行を数える17個（Track Vの題材から）。行の一致は 7→13。
- `faults.py TREE WORK [名前...]`: 直しを1つずつ外した12通り。`FLAGS=-I<TREE>/include` を渡す。どれも `tests/p2524/run.py` が落ちる。1つ約25秒。

## 残っていること

- 決まった形のloopの古い扱い（`source_current_loop`）が、`tests/p1364/N-extra-main.nl` で、定義は通るのに呼出しを断る。
- 2つの状態が入れ替わるloopは #2525。

## 試験の中の例まで比べる

`shim_newlangc.py` を `tests/pNNNN/run.py` にコンパイラとして渡すと、試験が作る全部の入力を2つのコンパイラに通し、判定が違うものを書き出す（試験そのものにはmainの結果を返す）。中の道は手元に合わせて直す。`.nl` の比較では、この違いは見えない。
