# 部分候補 #2659 の独立再実行

HEAD `7ef06944891ae0a125a6722e647585b17fc42e1f`、tree `fbef9472ef1ea40f08cec9ac9b17d141b2670e36`。GitHubのPR headを取得し、分離checkoutでGCC 14 Debug、frontendのみ、AddressSanitizerで `newlangc` をビルドした。 `tests/p2557/holding.py <newlangc> gcc-14 address` はexit 0。通常producerの返却と旧引数の終了の対照、旧引数を終了しない形、腕内のDeferred、既存のholding回帰を含む。Cのローカル再測定であり、独立F/Rと最終PR CIは別判定。

| 設定 | 実行値 |
| --- | --- |
| 構成 | `-DCMAKE_C_COMPILER=gcc-14 -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DNEWLANG_SANITIZER=address` |
| ビルド | `cmake --build <build> -j2 --target newlangc` |
| 再現 | `python3 -B tests/p2557/holding.py <build>/newlangc gcc-14 address` |

[部分候補](https://github.com/wakairo/NewLang_Compiler/pull/2659) · [Pの公開114本とnativeの証拠](https://github.com/wakairo/NewLang_Evidence/tree/355cca86e440122aa4dea1f3047a45cd7b66b2c9/cycle32/p/producer-exit)
