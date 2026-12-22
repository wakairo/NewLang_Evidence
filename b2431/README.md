# #2431 Track B: 証明済みの事実の台帳と停止原因

コンパイラは NewLang_Compiler main `e39871c649e3e5f8b8540242664f070107b38fd9`（frontendだけのRelease build）。Bが作った入力と公開済みのmainの試験例だけを使い、独立Rの入力・期待値は見ていない。結果の行は `名前 段階 診断` で、`native 0 0` は strict な gcc-13 の `-O0`／`-O2` で走って終了値が0だったことを示す。

| Path | 内容 |
| --- | --- |
| `facts/`、`facts.txt`、`facts-table.txt` | 範囲（0〜9）と非ゼロ（1〜9）を、運び方×使い方で組み合わせた例。`drop-*` は拒否すべき例 |
| `asym/`、`asym.txt`、`asym-nz.txt` | 同じ事実でも、整数型・演算・書き方で結果が分かれるかを見る対 |
| `kinds/`、`kinds.txt` | variant（`v-`）、参照先（`r-`）、資源（`s-`）の運び方。名前に `-n-` を含むものは拒否すべき例 |
| `reps/`、`reps.txt` | 351件・99件の原因ごとの縮小例。`-ok` が付くものは、同じ意味で通る対 |
| `ladder.tsv` | IFからMATCHへの書き換えで止まる351件に、7通りの最小の変更を加えた結果と分類 |
| `persite.json` | 書き換える箇所を1つだけにしたときの結果 |
| `ninety.tsv` | 未達99件を、mainと、関門を1つだけ外した試作（`patches/`）で比べた結果 |
| `loops/`、`arrays/`（と `.txt`） | ループの更新対象の表、`array_write_loan` の並べ替え |
| `guarded/`、`guarded.txt`、`guarded-X1.txt` | CHECKを通り、C17で止まる最小例。mainとX1の比較 |
| `patches/` | X1＝guarded usizeの受取証を出さない、X2＝形で見分ける特別なループを使わない、X3＝u8／usize変換の関門を外す。原因の切り分け専用で、修正案ではない |
| `lists/` | 351件（`ifm.txt`）と99件（`1c.txt`）の入力パスと最初の診断。`p2422/helper.nl` は #2428 が足した例なので351件から除く |
| `tools/` | 生成器と実行器。`rewrite.py` と `difftest.py` は p2422 の写し |

再実行の例: `python3 tools/kinds.py OUT && python3 tools/run.py NEWLANGC OUT/*.nl`、`python3 tools/ladder.py NEWLANGC LIST OUT`（LIST は `difftest.py` の出力）。
