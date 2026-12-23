# 段階Cに向けた再構築集合の基線（Track B）

NewLang Compiler main `103c058dc362e74732f79d1f86017387973bcdb5`、tree `ba8479b00b1562846237d128d4e9b151e5e83b9c`。測定前に、既存の再構築台帳の seed 70000–73999 の順序と、原本のある3,837件のサイズ・SHA-256 を照合した。163行は当初から oracle 上限で原本がない。生成器の Git blob は `f57ee279b745cd193a0e5aac07dc0c53079d17b1`。 [固定した生成器](https://github.com/wakairo/NewLang_Evidence/blob/a928db39fdfbd81a696ef63e5a6fb6175ccdae4b/b2456/fuzz56.py)

| 入力 | 固定 main での観測 |
| --- | --- |
| 正例2,638件 | 670件で CHECK、C17、GCC 14.2 O0、native まで成功。408件には実値の assert があり、262件は正常終了を確認。1,968件は CHECK の精度診断で停止。 |
| 拒否期待1,199件 | 1,199件すべて CHECK で拒否。137件は目的診断、1,062件は手前の精度診断。 |
| oracle 上限163行 | 原本の生成なし。 |

GCC には `-std=c17 -pedantic-errors -O0` を指定した。native は受理された正例の通常確保を各1回評価し、ソースの実値 assert を有効にした。行別の到達・分類は `results.tsv`、元の B 測定との比較は `prior_b_differences.tsv` に収録した。元の B 測定との段階別の差は0件。

前回の C は同じ生成器と seed 範囲で拒否期待1,159件、目的診断134件と報告している。前回の行別台帳を確認できておらず、40件の分類差と個々の原本の同一性は未解決。段階Cでは `manifest.tsv` の順序・期待診断・原本 SHA-256 と現 main での本測定を使い、旧 C の集計は当時の記録として保持する。 [前回の C 審査](https://github.com/wakairo/NewLang_Compiler/pull/2460#issuecomment-7990143749)
