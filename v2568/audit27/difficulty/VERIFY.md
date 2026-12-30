# 鍵なしの事前確認

固定コンパイラは `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`。GCC 14.2.0、Release frontend-onlyで、実行ファイルのSHA-256は `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。前回の比較と同じ版を使う。

CとPankの変更前ソースと手書きの変更後対照は、段1で各436件、段2・3で各466件に合格した。GCCの厳格C17 -O2と、ASan・UBSan付きの双方で照合した。Pankの3段は通常CHECKとC ABI生成を通過した。この段階で使ったモデルの応答は偽のデータで、有料送信は0件。 [段・言語・構成別の観測](preflight.tsv)

共通オラクルは入力規模、左右の独立容量、全モード、各確保失敗、余りの領域と旧長さの保全、一度の解放、モード1の右一時領域が未準備であることを確認する。値は各実装と別に組み立てる。手書き対照は実験の成立を確認するために使い、モデルへ送る固定資料は各段の仕様と変更前ソースに限る。

## 変更前の一段を再生

`PANK_V27_COMPILER` には固定版 `newlangc` の絶対パスを設定する。下は第1段の例で、段の番号は2、3にも替えられる。

```bash
mkdir -p /tmp/pank-difficulty-replay
"$PANK_V27_COMPILER" --check stages/1/base.nl
"$PANK_V27_COMPILER" --emit-c-library /tmp/pank-difficulty-replay/pank-1 stages/1/base.nl
gcc-14 -std=c17 -pedantic-errors -O2 -fno-builtin -I . /tmp/pank-difficulty-replay/pank-1.c oracle.c -Wl,--wrap=calloc,--wrap=malloc,--wrap=realloc,--wrap=free -o /tmp/pank-difficulty-replay/pank-1-check
/tmp/pank-difficulty-replay/pank-1-check 1 before
gcc-14 -std=c17 -pedantic-errors -O2 -fno-builtin -I . stages/1/base.c oracle.c -Wl,--wrap=calloc,--wrap=malloc,--wrap=realloc,--wrap=free -o /tmp/pank-difficulty-replay/c-1-check
/tmp/pank-difficulty-replay/c-1-check 1 before
```
