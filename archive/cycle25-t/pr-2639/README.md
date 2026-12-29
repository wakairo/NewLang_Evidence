# 第25回 #2639 所有権統合PRの再開Full

候補HEAD `8ce1245d4bde66eb0f67b6356e0fd9084cb27ef7` は、審査版 `5bca166c4cddc64d53c780bc1cdaad7722109ae0` と基点の実main `a79088160aa7c3b5d5674a97aef67394b9771148` を親に持つ。審査版からのファイル差分は0件で、tree `a59fcd11878d13bbe503890a15dd67ce988b3f01` が一致した。合成ref `eabaf8dd94b6d5b72529cea7bb200c81fec6a1cf` は実mainと候補HEADを親とし、同じtree。2026-12-29 16:00:18 UTCに `ci-full` を付与し、16:00:31に同HEADで再開した。 [PR #2639](https://github.com/wakairo/NewLang_Compiler/pull/2639) · [Gitオブジェクトとjobの個票](ci-observation.json)

先行の通常PRは `52558504034` と `52558504016`。11 workerの原ログは合成 `5892717c5d14a95eb7820fbf985b37df84222754`、通常PR、prefix `[p2557,p2596]`。必須8/8、実16/16成功。両必須の作成から最終jobまで1,344秒、3,739 runner秒。GCCで `p2557_holding.integration`・`p2557_owner_continue.integration`・`p2596_owner_result.integration` を実行し成功、GCCとASan a1のCLI台帳は各3,041件成功した。 [初回openedの個票と原ログ](opened-ci-and-excerpts.json)

| 再開後の自然run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52558617756](https://github.com/wakairo/NewLang_Compiler/actions/runs/52558617756) | 13/13成功 | 16:39:18 | 2,324 | 13,871 |
| [Production 52558617739](https://github.com/wakairo/NewLang_Compiler/actions/runs/52558617739) | 3/3成功 | 16:22:21 | 1,307 | 1,243 |
| 必須2本 | 16/16成功 | 16:39:18 | 2,324 | 15,114 |
| [早期 52558617678](https://github.com/wakairo/NewLang_Compiler/actions/runs/52558617678) | 2/2成功 | 16:08:41 | 487 | 560 |
| [Track T候補 52558617677](https://github.com/wakairo/NewLang_Compiler/actions/runs/52558617677) | 5成功・Trial ASan取消 | 16:22:10 | 1,296 | 3,293 |

起点は2026-12-29 16:00:34 UTC。経過はrun作成から最後のjob完了まで、runner秒は各job開始から終了までの和。必須8/8はapp ID 15368と同HEADの実job IDで照合した。範囲を決めた11 workerの実checkoutは `5892717c`、Full、prefix `[]`。実checkoutと観測時の合成ref `eabaf8dd` は親順・treeとも一致した。早期とTrialは必須外。 [jobとcheckの個票](ci-observation.json)

保持、所有者ループ、所有者結果の3登録は、それぞれ6構成で実行成功した。Productionで保持と所有者ループはf1、所有者結果はf2で実行された。GCCとASan a1でCLI台帳3,041件ずつに成功し、旧診断回帰の `p1968` と `p2524` も各6構成で実行成功した。 [実行行の原ログ](job-log-excerpts.json)
