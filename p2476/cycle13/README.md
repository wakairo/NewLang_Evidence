# 関係のない関数を足すとCを書けなくなる7本（#2476、第13回、2026-12-26）

基点は Compiler main `fb4fdf46`。GCC 14。**調査だけで、patchはどれも製品の候補ではない。** 道具の中の `/tmp/m13` は基点のtree、`/tmp/w` は道具とcompiler（`build.sh TREE OUT` で作る）。

- `split.py`：既存の全 `.nl` に関係のない関数を足し、CHECKとCの生成を比べる（7本を見つける。Tの集合の非公開分は見ていない）。
- `route-probe.patch`（compiler `nls`）：旧経路の4つの入口を記録・抑止する。`NLROUTE=1`、`NLSUP`=抑止する入口のbit（30で全部）、`NLREAD=1`=普通の読み方だけ。`route.py`（`route.tsv`：file、LiveTailの有無、OneBackingの有無、経路、全部抑止、関数を足した時、足して抑止）。`ord.py`（`ord.txt`）：普通の読み方が断る理由。
- `conv.py`（`conv.txt`）：`LiveTail` を、利用者が宣言した普通の `struct` に置き換える。
- `unrelated-function-probe.patch`（`nlt`）：`nl_transport_entry` の1行を緩めた版。`try7.py`。
- `owner-join-probe.patch`（`nlo`）：持ち主を運ぶ `struct` を、`OneBacking` と同じ道ごとの検査で合流させる版。`lt2.py`、`own2.py`、`cmpall.py`（既存の `.nl` の判定と生成Cが変わらないこと）。`own2.py` の「BAD swapped」は名前の重なりで止まるので、証拠に数えない。
- `fin.py`：7本を旧経路のCと比べて動かす（ASan/UBSan、確保の失敗つき）。
- `p30.py`、`loop30.py`、`one30.nl`：置き換えた後にCを書けない30本と、その切り分け。
