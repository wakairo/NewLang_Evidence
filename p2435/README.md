# #2435 の残り3件と、途中のreturnで配列の中身が違う形

- 対象: https://github.com/wakairo/NewLang_Compiler/issues/2435 と https://github.com/wakairo/NewLang_Compiler/issues/2437#issuecomment-7975509106
- 比較の基準: main `151ddf83937110e6eea45694643f671508b76bc8`

| 場所 | 中身 |
|---|---|
| `value-places/` | 値を書く場所を変えた手書きの例。`9.nl` は構文エラーの例、`e.nl` は通らない腕の中の具体値（残る制限） |
| `array-return/` | `d`=通る例、`n`=呼出しの後に0で割る例 |
| `results.txt` | 上の例の、mainとこの版の結果 |
| `loopfuzz-40000.txt` | 途中のreturnを含む乱数の本体を、独立した評価器と比較。`UNSOUND` と `VALUE` は0件 |
| `ctest.log` | 全CTest 1,683件。落ちた5件のうち、`p694` と `p1544` は環境、`p2300` は手元の写しに #2444 の試験修正がなかったもの、`p5_integer_conversion` と `p2290` は古い診断を期待していたもの。後の3件は直した後に合格 |
