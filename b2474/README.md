# #2474 本線への助言に使った試作（Track B、第8回）

基点は NewLang_Compiler main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8`、GCC 14.2.0、frontendのみのRelease。**使い捨ての試作で、製品の修正案ではない。** 全CTestとASanのcompilerは流していない。

| ファイル | 内容 |
| --- | --- |
| `link-field-join.patch` | フィールドに入ったリンクと `ptr` の選択を、合流で候補の集合として残す24行の試作 |
| `spec.py` | 実行時の条件を持つIFを片方の腕へ固定した版と、後続を両腕へ複製した版を、無変更のcompilerで検査する |
| `corpus_split.py` / `agg.py` | 固定4,000行で止まった入力について、IFの全経路を1本ずつ検査する。経路が48を超えるものは24本を乱数で選ぶ |
| `placement.py` | 条件付き挿入をブロック、貸出、関数の中に置いたときの差 |
| `run4k.py` | 固定4,000行の測定（CHECK、C17、GCC -O0、native） |
| `model.py` | 生成器のプログラムの上で、世界を分ける形と集合で合流する形の受理と、世界の数を数える模型 |
| `musl_model.py` / `growth.py` | `insque`／`remque` の模型と、独立な条件付き挿入を重ねたときの世界の数 |
| `emit_cmp.py` / `alpha.py` | 世界ごとに出力したC17の差 |
| `results/` | 上の結果。`base-3205cd0e.tsv` は無変更のcompiler、`link-field-join.tsv` は試作 |

入力は [固定4,000行](https://github.com/wakairo/NewLang_Evidence/tree/664c808a9d84656e5e6293020bce83608b7eb42a/archive/cycle7/b-frozen-inputs) と [助言者の146入力](https://github.com/wakairo/NewLang_Evidence/tree/0acb6318f192277b9ac0c68a774853dea414f5b1/advisor-probes/compiler-3205cd0) 、生成器は [fuzz56.py](https://github.com/wakairo/NewLang_Evidence/blob/a928db39fdfbd81a696ef63e5a6fb6175ccdae4b/b2456/fuzz56.py) 。スクリプトの中のパスは作業環境のもので、使うときに直す。
