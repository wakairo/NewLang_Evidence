# span の引数の道具（#2492、第10回）

実装と試験は Compiler の `tests/p2492/span_parameters.py`。途中の試作の patch は commit `371a8553` にある。

- `spanfuzz.py`：範囲を1〜3個受け取る関数の乱数（`span`、`Option`、配列の `ref`、`subspan`、関数から関数へ、同じ配列と別の配列）。Pythonの評価器が答えと範囲外を決め、受理した例は全部ASan/UBSanで動かして答えを比べる。`python3 spanfuzz.py 0 9000 newlangc`（約1分）。`show 種` でソースを出す。`NATIVE=0` は判定だけ。出力先は `/tmp/w/r`。
  - 使った種は 0〜9000（単独の版。PR 2504 と合わせた版は 9000〜15000 で、危険な1,970件の受理0、受理1,025件の答えの違い0）。危険な例2,946件の受理0、受理1,548件の答えの違い0。
  - 検出力：`linear_element_range` で範囲の引数の添字を無条件に認める版は、種 0〜3000 の危険な981件のうち904件を受理した。
- `spanarg-guard.py`：Track F の `f2495/spanarg.py` に `GUARD=1` を足したもの。同じ場所の `lib.py` が要る。
- `speed.py` と `bench.nl`：最大値、検索、写しを、手で書いた C の `(ptr,len)` と比べる。`newlangc bench.nl > /tmp/sp.c` の `main` を `pank_main` に変えてから流す。
