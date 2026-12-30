# 鍵なしの事前照合

Pankは前回と同じ固定Compiler `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、GCC 14.2.0、Release frontend-only。使ったCLIのSHA-256は `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。基準のC/Pankは179/168行。

共通オラクルは索引二つを使う実装とは別に、コマンド列と回答を計算する。各版とも10命令列で、境界、重複タグ、更新、削除、両方向の検索、無効命令、初期確保と更新中の失敗、失敗後の処理、前後の領域を照合した。

| 入力 | 各言語・各構成の実行件数 |
| --- | ---: |
| 基準 | 72 |
| 課題1の手書き成功対照 | 78 |
| 課題2の手書き成功対照 | 76 |

C/Pankの厳格C17 O2とASan＋UBSanで合計904件が成功した。モデルへ送る資料は基準ソースと当該課題だけ。手書き対照の指紋は試験前に固定した。手書きCとPankの生成CはGCC `-fanalyzer` の警告0。Pankの3版は通常CHECKとC ABI生成を通った。 [実行個票](preflight.tsv) · [手書き対照の指紋](reference-after.sha256)

## 公開基準を再生

`PANK_V27_COMPILER` に固定版 `newlangc` の絶対パスを設定する。次は各行をこのディレクトリで実行する。

```bash
mkdir -p /tmp/pank-index-store-replay
"$PANK_V27_COMPILER" --check base.nl
"$PANK_V27_COMPILER" --emit-c-library /tmp/pank-index-store-replay/pank-base base.nl
gcc-14 -std=c17 -O2 -pedantic-errors -Wall -Wextra -Werror -fno-builtin base.c check_driver.c -Wl,--wrap=calloc,--wrap=free -o /tmp/pank-index-store-replay/c-check
gcc-14 -std=c17 -O2 -pedantic-errors -Wall -Wextra -Werror -fno-builtin /tmp/pank-index-store-replay/pank-base.c check_driver.c -Wl,--wrap=calloc,--wrap=free -o /tmp/pank-index-store-replay/pank-check
python3 verify.py before /tmp/pank-index-store-replay/c-check
python3 verify.py before /tmp/pank-index-store-replay/pank-check
```

ASan＋UBSanの再生では `-O2` を `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -fno-pie -no-pie` に替える。各after対照の引数は `after_a`、`after_b`。モデルの候補は隔離環境からオラクルへ渡す。
