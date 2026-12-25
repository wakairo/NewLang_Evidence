# f2516：第12回の審査（Track F）

基点は main `4be6b586`（`src` は `e77ffc07` と同じ）。

- `alias.py`：Cから重なる番地を渡した時、mainが受理する本体の中で何が崩れるか。生成Cに手書きの入口を足し、GCC 14のASan/UBSanで動かす。
- `cside.c`：境目の確認の書き方の反例（掛け算が先に回る、先頭の一致だけを見る）。
- `typed-overlap.c`：`u32` と `u64` の範囲が重なると、`-O2` で古い値を読む。
- `export-strlen.c`、`export-abort.c`：公開する名前がCの標準の名前と同じ時の反例。
