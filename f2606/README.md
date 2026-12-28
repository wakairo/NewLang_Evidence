# 段Cの再審査の道具（Track F、PR 2606、85f344d7、2026-12-28）

- `heavy.py 種 本数 基準 候補…`：仕事の上限の近くまで証明を探す関数の乱数。合否、診断、Cを1字ずつ比べる。環境変数 `NLMIX`＝track-t-memo の `archive/cycle19-scale`（`mix.py`、`pank.py`）。
  **コツ：`src/semantic_check.c` の `ORDINARY_FUNCTION = 4000000` を、基準と候補の両方で6万や1.5万に下げて組むと、上限の近くの関数が増える。** `aa36b054` の失う受理は、本物の上限では400本で0本、下げると5,100本で5本見つかる。
- `leak9.py`、`leakmut.py 本数 種`：`may_specialize` の漏れ。`source_loop` で `summaries->specialized` を立てる所に `LEAK`、見分けた所に `SHAPED` と出す版（`/tmp/v9l-b`）で流す。
- `newmut.py 番号…`：断った結果の使い回し、仕事の量の退避、見分けに入れる欠陥11個（0は何もしない）。
- `longcmp.py -500-`：Tの `long.py --write` で作った長い関数の、答えと時間を比べる。
- 道のフォルダ（`/tmp/...`）は、その時の作業場所のまま。
- `../f2596/notediff.py`、`notetrue.py`：来ない腕の注意の増減と、注意が本当かをPythonで動かして確かめる。
