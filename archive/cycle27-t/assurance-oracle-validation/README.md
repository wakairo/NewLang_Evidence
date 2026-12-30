# 第27回 追加3段階試験のC基準とオラクルの検証

公開した試験は `eb2cb2a4ba154c08817f6d4ad195165410729790`。公開版の `api.h`、`oracle.c` とCのbefore 3本を検証時の5ファイルとバイト単位で照合した。Pankの生成Cは固定CLI `c7881021` のものを実行した。参照afterの翻訳単位はハッシュと結果を収録した。 [公開した試験と手順](https://github.com/wakairo/NewLang_Evidence/tree/eb2cb2a4ba154c08817f6d4ad195165410729790/v2568/audit27/difficulty) · [検証個票](observations.json)

## 実行と解析

GCC 14.2.0（Debian 14.2.0-19）、x86_64。CとPank生成Cは、3段・before/afterのそれぞれで、厳格C17 `-O2` とASan＋UBSanがすべて成功。24実行、合計10,944ケース。第1段は1実行436件、第2・3段は各466件。各段の対象範囲と変更前後は同じ入力から確認した。第2・3段では2回目の確保失敗も各30件含む。 [全実行の出力](observations.json)

GCC `-fanalyzer` の結果はCの6翻訳単位すべて終了0、Pank生成Cは第2・3段の両版で終了0。Pank生成Cの第1段はbefore/afterとも `analyzer-null-argument` で終了1。診断位置は、生成Cの長さでガードされた `memmove`。この第1段でも両版の動的オラクルとsanitizerは成功した。 [解析結果の個票と分類](observations.json)

## オラクルの校正

各段で、解放要求の欠落、重複要求、取消時の左だけの公開を個別に検出した。重複要求の対照では実解放を関数終了後まで遅らせ、一度だけ実解放した。公開だけ抑えて右一時領域の構築を残した対照も、全3段で解放直前のゼロ検査により拒否。12対照は想定したオラクル拒否で終了1、ASan/UBSanの診断は0件だった。 [想定拒否の出力](observations.json)

## 再現条件

候補の通常Cまたは固定CLIからの生成Cを、公開版の `oracle.c` と同じリンク条件で検査する。`ORACLE_DIR` に公開ファイルのディレクトリ、`CANDIDATE_C` に対象翻訳単位を指定する。生成Cと同じディレクトリに付随するheaderを置く。`STAGE` は `1`、`2`、`3` のいずれか、`PHASE` は `before` または `after`。

```sh
cc -std=c17 -O2 -pedantic-errors -Wall -Wextra -Werror -fno-builtin \
   -I "$ORACLE_DIR" "$ORACLE_DIR/oracle.c" "$CANDIDATE_C" \
   -Wl,--wrap=calloc,--wrap=malloc,--wrap=realloc,--wrap=free -o oracle-check
./oracle-check "$STAGE" "$PHASE"
```

sanitizerでは同じリンク条件を使い、`-O2` を `-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all -fno-pie -no-pie` に置き換える。実行時は `ASAN_OPTIONS=detect_leaks=1:halt_on_error=1`、`UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1`。静的解析は対象翻訳単位を `-std=c17 -O0 -pedantic-errors -Wall -Wextra -Werror -fanalyzer -c` で検査する。 [公開オラクル](https://github.com/wakairo/NewLang_Evidence/blob/eb2cb2a4ba154c08817f6d4ad195165410729790/v2568/audit27/difficulty/oracle.c)
