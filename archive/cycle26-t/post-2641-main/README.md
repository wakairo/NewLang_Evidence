# 第26回 #2641採用後の実main Full

#2641は2026-12-30 02:13:23 UTCに `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd` へ採用された。親は実main基点 `569d7452c85284e4d437b567eda9417f9938abb8` と採用HEAD `d44c723946d733950235b88b37ca120c0f669e7e`。tree `a42250ab673f988b7987e0cd8bfa0fdf0100de6d` は採用HEADと一致し、ファイル差分は0件。両run完了後のmain refも同じSHAを示した。 [PR #2641](https://github.com/wakairo/NewLang_Compiler/pull/2641) · [採用前の通常PR証拠](https://github.com/wakairo/NewLang_Evidence/tree/df3285b9a2f69df708bda560cf77c8493668b76e/archive/cycle26-t/pr-2641)

| 採用後の自然push run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52660985249](https://github.com/wakairo/NewLang_Compiler/actions/runs/52660985249) | 13/13成功 | 02:53:26 | 2,401 | 14,550 |
| [Production 52660985165](https://github.com/wakairo/NewLang_Compiler/actions/runs/52660985165) | 3/3成功 | 02:35:50 | 1,345 | 1,507 |
| 必須2本 | 16/16成功 | 02:53:26 | 2,401 | 16,057 |

作成は2026-12-30 02:13:25 UTC。経過はrun作成から最終job完了まで、runner秒は各job開始から完了までの和。app ID 15368の必須8/8を同SHAの実job IDで照合した。11実行枠の原ログは実checkout `d6cb9442`、Full、prefix `[]`。Production f1は739件、f2は740件。GCCとASan a1のCLI台帳は各3,041件成功した。 [jobとcheckの個票](ci-observation.json)

`p2011_composed_post_loan_readonly_result_use.integration` はGCC Debugで19.97秒、GCC Releaseで18.56秒、Clangで13.98秒、UBSan u1で41.68秒、ASan a3で83.04秒、Production f2で15.44秒で実行成功。保持、所有者ループ、所有者結果もそれぞれ6構成で実行成功した。 [実行行の原ログ](job-log-excerpts.json)
