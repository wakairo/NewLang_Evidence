# 関数ごとに別の世界で検査する版（PR 2595、#2567、第19回、Track P）

- `edgefind.py`: 境目の行数を探す（測定用に、切り替える時に LARGE と出すコンパイラ `nl_t` が要る）。`edge.py OLD NEW 始め 終わり`: 値を1行ずつ増やし、合否と診断を比べる。`edgerun.py`: 境目の前後のCを動かして比べる。
- `pubn.py OLD NEW 番号 分ける数 出力`: 公開の集合の合否、診断、C。`rp.py`: リポジトリの `.nl`。`behav.py`: Cの文が変わる物を動かす。
- `lib2.py`: 題材ごとの時間とメモリ（検査とC）。
- `grow-m.md`（main 64ecc574）、`grow-d.md`（PR 2595 の少し前の版）、`grow-s.md`（要約の試作、`NL_SUM=21 NL_SPANALL=1 NL_FOREIGN=1`、再帰は途中で止めた）: Tの `grow.py` の結果。

パスは作業場の `/tmp/p19` のまま。題材は Track T の公開の保管から作った `/home/user/w/p2567/pub`。
