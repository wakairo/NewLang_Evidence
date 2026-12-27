# `assert` に書ける式と `!`（2026-12-27、main 9f7aa67a、未採用）
- 文は `../../cycle18_spec/spec.patch`（A12〜A15 を1つにした。main ce8024e5 に当たる）。
- `forms.py`、`not_forms.py`：今のmainと試作（`../operators/prototype.patch`、`OPS=4 OPSA=1`）の受理。
- 試作の手抜き：`assert` の中の `if`、3文字の名前の変換（`u64(n)`）、`mN` の計算も通る。文では、どれも書けない。
