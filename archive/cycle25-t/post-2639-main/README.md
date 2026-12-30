# 第25回 #2639採用後の実main Full

2026-12-29 23:53:51 UTCに#2639が `10eea5501a918dfee4b5abd6d59a51be20220d4e` へ採用された。親は実main基点 `a79088160aa7c3b5d5674a97aef67394b9771148` と採用HEAD `8ce1245d4bde66eb0f67b6356e0fd9084cb27ef7`。tree `a59fcd11878d13bbe503890a15dd67ce988b3f01` は採用HEADと独立審査版 `5bca166c` に一致し、採用HEADとの差分は0件。run完了後のmain refも同じSHAを示した。 [PR #2639](https://github.com/wakairo/NewLang_Compiler/pull/2639) · [独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8203863375)

採用直前の23:53:26 UTCに、厳格mainルールにある8件について、同HEADの最新check IDが保存済み再開Full `52558617756`・`52558617739` の成功jobに一致した。再開Fullの実checkout `5892717c` とPR合成ref `eabaf8dd` は親順とtreeが一致した。 [採用直前の照合個票](pr-2639-latest-gate.json) · [再開Fullの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/bfa7864d3f4e45d036bfff8d1488a7c0602d9b74/archive/cycle25-t/pr-2639)

| 採用後の自然push run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52640788259](https://github.com/wakairo/NewLang_Compiler/actions/runs/52640788259) | 13/13成功 | 00:23:50 | 1,796 | 12,789 |
| [Production 52640787937](https://github.com/wakairo/NewLang_Compiler/actions/runs/52640787937) | 3/3成功 | 00:09:53 | 959 | 1,523 |
| 必須2本 | 16/16成功 | 00:23:50 | 1,796 | 14,312 |

起点は2026-12-29 23:53:54 UTC。経過はrun作成から最終job完了まで、runner秒は各job開始から完了までの和。必須8/8はapp ID 15368と同SHAの実job IDで照合した。11実行枠すべての原ログで実checkout `10eea550`、Full、prefix `[]` を確認した。 [jobとcheckの個票](ci-observation.json)

保持、所有者ループ、所有者結果、診断回帰 `p1968`・`p2524` の5登録はそれぞれ6構成で実行成功。Production f1は739件、f2は740件。GCC・ASan a1のCLI台帳は各3,041件成功した。 [実行行の原ログ](job-log-excerpts.json)
