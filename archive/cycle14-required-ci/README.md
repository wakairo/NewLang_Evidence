# 18件の分け方と、必須CIへ足す405本（#2535 の4、2026-12-26）

- `by-test.md`: 前回の1本目の候補 `4927da4f` で落ちた18の試験が作る812の入力を、main `fb4fdf46` と比べた数。採用済みの `4927da4f`..`2fea4de4` の試験の差分は、この分類のために読んだ。
- `generated.tar.xz`: 405本（`tests/generated/pNNNN/<SHA-256の先頭12字>.nl`）。選び方は「PRで流れない試験（0.2秒以上）が作る、追跡されていない入力のうち、試験番号と、断る理由の組ごとに、一番短い1本」。
- `corpus-rows.tsv`: `ci/minimum/corpus.py` の表へ足す行（main 926f45df の答え）。`corpus-rows-fb4fdf46.tsv` は、入れ直しの確認に使った前の答え。
- `obs.py`、`sel.py`: 入力を集めた後の、比べ方と選び方。入力は `shim.c`（`newlangc` の前に置き、渡されたファイルを写す）で、全 `integration` の試験から集めた。
- `history.py`: 過去の5回のmergeで、同じ選び方がどれだけ見つけるか。
