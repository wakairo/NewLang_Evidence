# 第7回の基線（Track C）

Compiler main `103c058dc362e74732f79d1f86017387973bcdb5`、tree `ba8479b00b1562846237d128d4e9b151e5e83b9c` を GCC 14.2.0 の Debug frontend-only でビルドした。通常の `newlangc` で、#2417 の固定入力を確認した。

| 入力 | 固定 blob | 基線での観測 |
| --- | --- | --- |
| `t2_fn.nl` | `a6327f2ff9049813c531e34f89828d7de105ef7a` | CHECK exit 3、`P8-SIGNATURE-PRECISION`、3:1–27:2 |
| `t2_inline.nl` | `bf4c6383e6828796a103e9557c6ea14f99252788` | CHECK と C17 が成功し、strict GCC O0/O2 の各7条件で実行結果が一致 |
| `t2_helper.nl` | `bd22a09a24c9c8880029a61522c381ef8e7c6fad` | CHECK と C17 が成功し、strict GCC O0/O2 の各7条件で実行結果が一致 |

入力は [V #2417 の固定ソース](https://github.com/wakairo/NewLang_Evidence/tree/288391f281fcb652e9f3cf9bbb40ad6b6624cb73/v2417/pank) にある。正例は、全確保成功と1〜3番目の確保失敗それぞれについて、その1回だけが失敗する場合と以降も失敗する場合を確認した。実行時の `assert` を有効にし、双方向リンクの観測値と、[元の malloc/free トレース](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/tests/p2429/trace.c) で確保・解放の対象と順序を照合した。最初の拒否と各実行の結果は `baseline.json` に収録した。

`python3 verify_t2.py <newlangc> <gcc> <trace.c> <出力先> <ソース...>` で同じ観測を再実行できる。この測定は #2463 の既知入力であり、独立 R の新規原本の成績には含めない。LLVM、Clang、sanitizer はこの測定では未実行。
