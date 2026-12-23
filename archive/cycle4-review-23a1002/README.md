# 統合版（PR #2446、HEAD 23a1002711cbe7859edc48461226d45d91863eea）の確認

- tree: `46b9fffcb49a12451b4f599cb6f0b1ac98dbb71b`。main `151ddf83`、#2444 `4f52ecae`、#2445 `f782274a` を祖先に含む。
- 3つのHEADを改めてmergeした結果との差は、READMEのClangの版の文面だけ。
- 手書きの例（`l`、`q`、`h`、`g`）の結果は、`f782274a` での結果（`../cycle4-review-f782274/`）と1byteも違わない。`k` は `../cycle4-review-f782274/array-helper-index/` の例で、停止原因は変わらない。
- 乱数の比較を gcc-14（14.2.0）で実行: `lp5.py` 600件（違反300件はすべて拒否、正しい300件のうち183件がnative）、`cv.py` 600件（違反300件はすべて拒否、正しい300件のうち219件がnative）。誤受理0、値の違い0。
- GCC 13 でのconfigureは、版を示すエラーで止まる。生成したCの先頭には版の確認がある。
- `zero-compare-warnings/`: `3a7df794` で、生成Cに `x < 0` は常に偽という警告が出た6件（`vf.py` の乱数program）。`f782274a` 以降は警告が出ない。
