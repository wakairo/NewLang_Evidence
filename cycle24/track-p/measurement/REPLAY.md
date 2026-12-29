# 公開原本を使った測定の再現

`historical-sources.tsv` は7つの公開Evidence commit、`historical-inputs.tsv` はそのcommitの path、Git blob、SHA-256、助言時に受理されたかどうかを記録する。固定commitを取得し、各pathのblobを、blob IDの先頭16文字と `.nl` を結んだ名前で1つの入力ディレクトリに置く。入力は550個で、重複blobは無い。

通常比較は固定Compiler基点と候補を GCC14.2 Release、frontend-only で構成する。別の測定用worktreeにだけ `published-observer.patch.gz` を展開して当て、同じ構成で本体なしの試行を記録する。普通の判定も最後まで実施するため、測定器なしの判定と先頭診断を別途比較する。測定器は定義の試行だけで使う。

強制本体検査の比較用では候補の別worktreeに `body-only-measurement.patch.gz` を展開して当て、`NEWLANG_SUMMARY_ENTRIES=never` で別バイナリを組み立てる。`tools/measure.py` に `--variant bodies-only <実行ファイル>` を指定すると、この比較用バイナリで定義の通常探索を呼出し先の本体で進める。通常候補は `--variant candidate-stock <実行ファイル>` として扱う。

入力別の `.jsonl.gz` は各CLIの終了・先頭診断、測定器が見た定義、wall、ユーザー・システム時間、最大RSSを保持する。解凍した通常・本体なし・強制本体検査の3通りを、`tools/summarize.py <通常JSONL> <本体なしJSONL> <強制本体検査JSONL> <出力先>` で集計する。
