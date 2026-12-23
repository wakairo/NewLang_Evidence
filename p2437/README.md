# #2437 普通のloopで外側の場所を更新し、構造体やsumを持ち回る

- 対象: https://github.com/wakairo/NewLang_Compiler/issues/2437
- 比較の基準: NewLang_Compiler main `151ddf83937110e6eea45694643f671508b76bc8`
- 固定HEAD: `3a7df794c4e9dcbba042d9d2f9eeb08287ba65dc`
- 環境: gcc 13.3、clang 18.1、Debug build、`NEWLANG_FRONTEND_ONLY=ON`

| 場所 | 中身 |
|---|---|
| `results/cases.md` | 追加した試験の負例、未対応、正例が、mainとこの版でどの検査に届くか。負例はどれも、名前の示す検査で止まる |
| `cases/next-iteration/` | 手で書いた例。`n-`=危険な例、`p-`=安全な例 |
| `cases/pointers/` | 外側に残るリンクの例。更新中にリンクを持つ形は、安全な例も `P14-LOOP-STATE` で止まる |
| `cases/skipped-operand/` | `&&` や `\|\|` の、実行されない右辺の中の要素アクセス |
| `results/hand-cases.txt` | 上の3つの、mainとこの版の結果 |
| `results/sweep-main-to-new.txt` | 既存の `.nl` 2,386本の前後比較。変化のあったものだけ |
| `results/moved-1c.txt`, `moved-ifm.txt` | 書換えの試験。99件（貸出しの中へ移動）と351件（IFからMATCH）の動き |
| `results/loopfuzz-30000.txt` | 乱数で作った本体を、8種の置き場所で書いて独立した評価器と比較。`VALUE` は `gcc/` の件だけ。`MODE` は、参照を読み直す形だけが証明できないもの |
| `results/loopmeta-30000.txt` | 同じ生成物で、改名、宣言の追加、仮引数の並べ替えで結果が変わらないこと。`loopcode` は、loopの外なら確定的な誤りになるものが、loopでは証明不足と出るもの |
| `results/ctest-final.log` | 全CTest 1,682件。落ちた3件のうち `p2300` は古い期待が原因で、試験だけを直して合格（固定HEADに含む）。`p694` はroot、`p1544` はClangのUBSanランタイムがない環境が原因 |
| `gcc/` | gcc 13.3 の誤最適化。既知で修正済みのPR114207と確定し、https://github.com/wakairo/NewLang_Compiler/issues/2443 で扱う |
| `tools/` | 再現用。`loopfuzz.py BIN 開始 本数 出力先 [何本おきにnativeへ]`、`loopmeta.py BIN 開始 本数`、`reach.py`、`sweep.py BASE NEW`、`difftest.py OLD NEW 規則 対象`。`/tmp/w` を作業場所にしている |
