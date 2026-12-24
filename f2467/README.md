# F #2467 — 統合候補 `b026fb8a` の確認

- `return_mark_uaf.nl`：**誤受理。** CHECKは0、生成Cは実行時に解放後の使用（GCC 14.2、ASan）。`Return` を通る回数が1つの経路で64を超える時だけ起きる。
