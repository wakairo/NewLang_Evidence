# 「解放した所で選択を終える」試作の続き（#2476、第12回と並行、2026-12-25）

基点は Compiler main `4be6b586`。GCC 14。試作はmainに入れない。道具の中の `/tmp/w`（道具と試作のcompiler `nl`）、`/tmp/pr`（patchを当てたtree）、`/tmp/env.sh`（gcc-14をPATHに置く）は実行した時の置き場所。

- `prototype-end-at-release.patch`：`4be6b586` に当てる（`git apply`、`build.sh TREE OUT`）。**`cycle11/` のpatchの代わりに、こちらを使う。** 直した欠陥は2つ。
  1. 範囲の中の道が16本を超えると、残りを調べずに終えていた（誤受理）。`NLBUG=1` で元の動きに戻る。`bug.py`（`bug.txt`、終了コード。`3b` が直す前）。
  2. 試行の上限で断る時に、無くなった記録を指したまま抜け、検査が終わらないことがあった。
- 環境変数：`NLPROTO` 0=なし（mainと同じ）、1=第11回の試作（終えた後に使う名前があれば終えない）、2=比べずに終える誤った版、3=使い続ける名前も、指す先の中身が同じなら終えてよい。`NLTRIALS`・`NLITEMS`=試行・項目の累計の上限。`NLSTAT`、`NLWALK`=内訳の表示。
- `table.py`（`table.txt`）：4つの観点の、差が消える例と残る例の対。各行は、選択の数と、NLPROTO 0、1、2、3 の終了コード・診断・時間・保つ道・試行。2の直前に測ったので、上限の無い測定だけに使う。
- `hap.py`（単独）、`hap2.py`（リンクと同じ道で選ぶ）：2つの経路から返す `HeapArray`。
- `caps.py`（`caps.txt`）：上限と、減る例・断るまでの時間（乱数3,000＋手書き140）。`who.py`（`who.txt`）：手書きのどの例が減るか。
- `ret.py` `ret2.py` `ret3.py` `hole2.py` `badsweep.py`：戻り値の差の探索（`badsweep.py` は誤り240例）。
- `nat.py`（`native.txt`）：試作が受理したプログラムを、確保を1回ずつ失敗させて動かす（ASanとUBSan）。`tests/p2507/trace.c` を使う。
- `sweep2.py`（`sweep.txt`）：既存の全 `.nl` の判定が変わらないこと。`flatfuzz.py`、`flat_.py`：第11回の道具の写し。
- `unreached-heap-array.nl`：試作と関係なく、mainがCHECKを受理し、`gcc` が通らないCを出す例。`red.py` で縮めた。
