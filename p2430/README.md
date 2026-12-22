# #2430 証明済みの範囲を、値の受渡しの後でも使う

- 対象: https://github.com/wakairo/NewLang_Compiler/issues/2430
- 比較の基準: NewLang_Compiler main `e39871c649e3e5f8b8540242664f070107b38fd9`
- 固定HEAD: `7e5c57ce0a742aa0e3bdd24889fd7897c3799520`
- 環境: gcc 13、clang、Debug build、`NEWLANG_FRONTEND_ONLY=ON`

| 場所 | 中身 |
|---|---|
| `pairs/` | Issueの対、Cの追加分（y1〜y3）、矛盾する条件の対、payloadへの書込み。`usize/` は整数型を替えたもの |
| `results/pairs.txt`, `pairs-by-type.txt` | 名前、main、新しい版の順。`native 0` は厳格なC17とUBSanで実行して終了0 |
| `results/sweep-main-to-new.txt` | 既存の `.nl` 2,385本の前後比較。変化のあったものだけ |
| `results/moved-*.txt` | #2424 の書換え3種を、書換え後の形だけ止まる件数で比較。`1`=再帰Node、`1c`=貸出しの中へ移動、`ifm`=IFからMATCH |
| `results/fuzz-*.txt` | 乱数生成と独立した評価器との比較。`C17REJECT` と `CC` は下の制限。`UNSOUND`、`PERCALL`、`CALLONLY`、`REGRESSED`、`RUN` は0件 |
| `results/ctest-before-usize.log` | `usize` の修正と負例の更新の前の全CTest。落ちた一覧が、正例へ変えた負例の由来 |
| `results/ctest-final.log` | 固定HEADのsourceでの全CTest。落ちた5件のうち、`p1957`、`p1961`、`p2186` は古い期待が原因で、直した後に合格（試験だけの変更）。`p694` はroot、`p1544` はClangのUBSanランタイムがない環境が原因 |
| `limits/` | 残った制限と、mainにもある別の不具合の最小例 |
| `tools/` | 再現用。`fuzz.py BIN BASE 開始 本数 出力先 [nat]`、`sweep.py BASE NEW`、`difftest.py OLD NEW 規則 対象`。`/tmp/w` を作業場所にしている |

## `limits/`

| ファイル | 今の結果 | mainとの違い |
|---|---|---|
| `dead-arm-returns.nl` | `INTEGER-ARITHMETIC-PRECISION` | 同じ。#2430 の未達 |
| `sum-then-loop.nl`, `loop-then-sum-called-twice.nl`, `two-writes-in-one-arm.nl` | `P3-INTERNAL` | 同じ |
| `narrowing-beside-a-struct.nl` | `P3-UNKNOWN-CALLEE` | 同じ。範囲の診断になるべき形 |
| `store-own-value-in-a-loan.nl` | CHECKは通り、`V1-BACKEND-UNSUPPORTED` | 同じ。乱数の `C17REJECT` は、ほぼこの形 |

`CC` は、`usize` を `usize(0) より小さいか` で比べるコードに、gccの `-Wtype-limits` が警告を出すもの。mainの生成Cも同じ。
