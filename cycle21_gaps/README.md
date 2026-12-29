# 第21回：仕様の未達の分け方（#2557）と、`consume_array` の errata 案（#2560）

- `gaps.py NEWLANGC`: 未達ごとの、一番小さい正しいプログラム。I は実装で直す、S は仕様の側、L は後で、D はもう通る。C が出るかまで見る。動かした答えと、断るべき誤りの例は見ない（条項の表と、直す人の試験が見る）。
- `main-8df83439.md`: その結果。
- `consume-array.patch`: main 8df83439 に当てた文案。採用され、PR 2616（errata E7）でmainに入った。
- 条項の表（`track-t-memo` の `archive/cycle17-clauses/clauses.py`）と、機能の組合せ（同 `cycle17-triples/triples.py`）を 8df83439 で流し直した結果は、`clauses-8df83439.md` と `triples-8df83439.md`。
- `s30-cut.py`: 第18回の原本 S30 から、関係の無い呼出しを1つずつ外した版。どれか1つを外すと通る。

- `unchecked.py`、`unchecked-8df83439.md`: 関数の中とくり返しで使う `unchecked ref_from_ptr` の、受理すべき例と断るべき例。決まりの文は #2557。
- `*-fb131b48.md`: 第21回の最後のmain `fb131b48` で流し直した結果。条項の表は `track-t-memo` の `clauses.py` を gcc-14 で流した（`PATH` の `gcc` が13.3だと、Cの列が全部落ちる）。
