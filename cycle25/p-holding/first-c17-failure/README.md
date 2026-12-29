# §18.1c 最初の native 停止

固定候補 `fa82552e54fd9350b88d3fd34933c465ec1ea647`、tree `8b13b0491befa94c60ba7ae3757060ca68fab25e`、Release frontend SHA-256 `63bde46e4196882e63702895e48faaf42e2955e4c3fe45cf97feb5c994bd15bd`。CHECK と named C17 は公開 Node 原本で exit 0。GCC 14.2、strict C17、`-O0`、確保を拒否しない最初の実行で SIGABRT。最初の stdout/stderr は空で、行列はそこで停止した。

`original.c` の SHA-256 は `a3d91a67899270e92fdec87c02f77565f37b97d807d7e9bfa3307c37815c5d52`。同一 C の保全コピーを使い、`--wrap=abort` とバッファリング無効の一回の診断再現で、40-byte の二件が確保された後、解放前に exit 134。trap は元の `abort` を呼ぶ。`abort-site.log` は `nl_fn_11` の戻り先を示す。関数の switch は Empty のみを持ち、Held の正当な実引数で `default: abort()` に入った。

比較 checkpoint `ec0adb0256cba0b0f3206c135bfb3ce78643a91a`、tree `38b92da13eccd1380dd21812b674a95db2908ecf`（binary SHA-256 `7180b149264f495ccd225d7ef451db8b13589d6c038b83fe9f240f434cbcf345`）は、実呼出しごとの CHECK 本体を生成 C の同じ個別呼出しに結び直した。固定2原本を含む GCC/Clang の120実行で、成功時の旧値・新値、最初・第二確保失敗、実解放順が一致した。詳細は隣接する `case-body-control` の記録を参照。
