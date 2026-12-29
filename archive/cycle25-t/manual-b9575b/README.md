# 第25回 Domain終端の先行手動Full

審査版 `b9575be3a15a33a664e8d3190246cafc4bed8dac`／tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e` を `cycle25/review-domain-terminal` で手動実行した。両方とも `workflow_dispatch` の初回。採用前の観測で、PRの必須チェックと採用後mainの記録はそれぞれ別に扱う。 [固定コミット](https://github.com/wakairo/NewLang_Compiler/commit/b9575be3a15a33a664e8d3190246cafc4bed8dac) · [個票](ci-observation.json)

| 手動run | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52560547595](https://github.com/wakairo/NewLang_Compiler/actions/runs/52560547595) | 13/13成功 | 16:47:40 | 2,222 | 13,522 |
| [Production 52560548142](https://github.com/wakairo/NewLang_Compiler/actions/runs/52560548142) | 3/3成功 | 16:26:37 | 959 | 1,443 |
| 手動2本 | 16/16成功 | 16:47:40 | 2,222 | 14,965 |

両runは2026-12-29 16:10:38 UTCに作成された。経過は作成から最後のjob完了まで、runner秒は各job開始から完了までの和。範囲を決めた11実行枠すべての原ログで、実checkout `b9575be3`、Full、prefix `[]` を確認した。 [checkoutと範囲の原ログ](job-log-excerpts.json)

`p2557_holding.integration` と `p2557_owner_continue.integration` はGCC・GCC Release・Clang・UBSan u1・ASan a3・Production f1で実行成功。`p2596_owner_result.integration` はGCC・GCC Release・Clang・UBSan u2・ASan a1・Production f2で実行成功した。GCCとASan a1のCLI台帳は各3,041件、Production f1とf2のFullはそれぞれ739件と740件が成功した。 [実行行の原ログ](job-log-excerpts.json)
