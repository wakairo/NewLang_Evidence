# #2492 確かめた範囲を、値の使い道まで運ぶ（Track P、2026-12-24）

基線は main `32df9c81`。候補は NewLang_Compiler の branch `claude/project-thread-e26tky`。

| ファイル | 使い方 |
| --- | --- |
| `spellings.py COMPILER 件数 SEED` | 同じ確認の別の書き方（if／match／assert／関数／名前／項の順）。正しい版は、範囲外の実引数も含めて実行結果まで比べる。壊した版は確認を1つだけ弱める |
| `rangefuzz.py COMPILER 件数 SEED` | 和、差、`subspan`、書き換わる局所、分岐、loopの乱数。受理した版を、コンパイラを使わない評価器で300入力ずつ確かめる |
| `mix.py`、`mix2.py`、`one.py` | リンクの選択と計算が同じ呼出しにある形。#2493 と合わせた版のため。Fの `f2495/` の `lib.py`、`pth.py`、`t1.py` を隣に置く |
| `cores.txt` | Track Vの18件（ok／bad／alt）。列は 基線、候補 |
| `scale-2492.tsv` | Track Tの測定器の結果 |
| `with-2493.patch` | 候補の上に、#2493 の `60299124` を合わせた差分。結び目は `paths_closed`（閉じた呼出しの中の計算を、戻った後に読まない）と `same_continuation.c` の `span_open` |
| `trace.sh` | C17の計画が最初に断るノードを表示する。src を一時的に書き換えるので、試験と同時に流さない |
| `sweep.py`、`asanall.py` | 既存の全 `.nl` の前後比較と、ASanのコンパイラへの一括投入 |
