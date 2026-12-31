# 公開入力の再現

GCC 14.2.0、CMake 3.31.10、Release `NEWLANG_FRONTEND_ONLY=ON`。Pankコンパイラは `e32956140c001e4dcfa0234479d8ddaab4a70ba9`、入力はEvidence `acbe556e92a86a170172242c49b6c2cc7a7bcfcc` の `advisor-probes/compiler-e3295614`。観測は固定の通常CHECKと名前付きC17。 `export(c)` の行だけ通常のCライブラリ生成を使った。本記録はnativeの再採点を含まない。

`entries.tsv` は公開原本110本と新規の4/5選択スケール対照4本。114本の両入口の組は、両受理71、両終了値3が27、CHECK受理/C17終了値3が14、CHECK受理/C17終了値4が2。独立Rの分母には使わない。

| 固定原本 | ptr | HeapArray |
| --- | --- | --- |
| 実行時の選択14組 | 両拒否10、CHECKのみ受理4 | 両受理14 |
| 6綴り（固有raw入力） | 両受理1、両拒否5 | 対応の同ファイルなし |
| 通常loopからhelperを呼ぶs1–s5・t1 | CHECKのみ受理6 | 両受理6 |
| d1・d2・d4・e1・e2・e7 | 両拒否6 | 両受理6 |
| 4/5個の独立な選択を閉じる新規対照 | 両受理2 | 両受理2 |

助言READMEにある5選択の生成原本は当該コミットから取得できない。新規4/5対照はそれぞれの腕で選ばなかった方を閉じ、選択結果も次の組の生成前に閉じる、定数条件の別の形。同一の上限付近の事例を再現したものとしては数えない。

実行例

```bash
python3 replay.py /path/to/newlangc /path/to/advisor-probes/compiler-e3295614 /path/to/observed
python3 summary_audit.py /path/to/newlangc /path/to/compiler-source /path/to/advisor-probes/compiler-e3295614
```
