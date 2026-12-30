# 第29回 Track P　二つの独立した所有者形式引数

固定実mainは `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。候補は `654214f6d691bfb984c4766334d7213289b2ca25`、tree `1be9c54189062514ad57bf9af0128fd685af1552`。 [指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853)

- 公開m1は基線で `P8-SIGNATURE-PRECISION` (CHECK・名前付きC17とも終了3)、候補で両入口終了0。公開9本の残る8本は候補でも基線と同じ先頭診断。全拒否対照で名前付きC17を保全。 [比較結果](run/public.tsv)
- 定義では各所有形式引数のタグ組合せを独立した世界で検査し、すべて通った段階で既存のタグ証拠を公開する。実呼出しは各形式引数に入る値の所有関係を検査する。各正常・return退出で、各元直和・元root／incarnation・元Allocation／backing・元LifetimeDomainの終了を照合する。別形式引数間の出自を推定した事実は利用しない。
- 追加回帰は二つの異なる値、空×空、各確保の失敗、明示Return／通常退出、直接二MATCHの構文を含む。片方の終了漏れ、早期Returnの前の終了漏れ、同じ形式引数の再消費を拒否し、名前付きC17を保持する。親の既存3,043入力に先頭合否差分0、追加1入力を含め3,044件を追跡。GCC 14.2とClang 23.1.3で厳密C17とASan＋UBSanのholdingを照合。clang-format 23.1.3で変更したCを照合。 [コンパイラ追跡](run/corpus.txt) · [実行構成](run/holding.tsv)
- 公開9本は開発・既知回帰のための対照。非公開独立試験の入力、期待、各ケースの結果は取得していない。公開ブランチ・PR・採否はCの作業。
- 公開原本の差分なし。h06/h07/h09/h17/m1/m3/m4は第28回の助言役の `held-out/own`、A2/B4は同じ固定版の `summaries` から取得した。 [原本](https://github.com/wakairo/NewLang_Evidence/tree/75054a6e84854054a91eb7cb97f6f9033a369ffb/advisor-probes/compiler-0a4864c9)

## 再現

両版の完全SHAを別々のcheckoutで取得し、GCC 14.2を用いて各 `CC=gcc-14 cmake -S COMPILER -B BUILD -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF` と `cmake --build BUILD --target newlangc --parallel 2` を実行する。

```bash
sha256sum -c INPUTS.sha256
python3 replay-public.py BASELINE_BUILD/newlangc CANDIDATE_BUILD/newlangc
```

候補checkoutで `python3 ci/minimum/corpus.py CANDIDATE_BUILD/newlangc` を実行する。holdingは `python3 tests/p2557/holding.py CANDIDATE_BUILD/newlangc COMPILER SANITIZER`。実行した `COMPILER` は `gcc-14` と `clang-23`、`SANITIZER` は `none` と `address,undefined`。

採用候補の完全な変更は `source.patch.gz` にも保存した。固定基線の新しい作業木で展開し、`git am` で確認できる。
