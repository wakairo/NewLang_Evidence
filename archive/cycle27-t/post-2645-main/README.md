# 第27回の起点 c7881021 第26回採用後main Full

#2645採用後の実main `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` は、`d6cb9442ea4539baaeb803d6ced3c84cc545a6bd` と `a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d` を親に持つ。tree `02e6e31ea512f666b2e17df03bad03e519205e39` は採用HEADと一致し、候補からのファイル差分は0件。 [採用PR](https://github.com/wakairo/NewLang_Compiler/pull/2645) · [起動時の確認記録](https://github.com/wakairo/NewLang_Evidence/blob/539a690746574f774b5bf0744c6364ac312945b5/archive/cycle26-t/post-2645-main-start.json)

| 自然push run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52671582583](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582583) | 13/13成功 | 04:06:56 | 2,146 | 16,078 |
| [Production 52671582581](https://github.com/wakairo/NewLang_Compiler/actions/runs/52671582581) | 3/3成功 | 03:45:18 | 848 | 1,610 |
| 必須2本 | 16/16成功 | 04:06:56 | 2,146 | 17,688 |

作成は2026-12-30 03:31:10 UTC。経過は作成から最終job完了まで、runner秒は各job開始から完了までの和。app ID 15368の必須8件を同SHAの成功実job IDに照合した。11実行枠の原ログは実checkout `c7881021`、Full、prefix `[]`。GCCとASan a1のCLI台帳は各3,041件で、Production f1とf2は739件と740件が成功した。 [個票](ci-observation.json)

`p2199_owner_view.unit`、`p2199_owner_rejection_rollback.unit`、`p733_local_owner_source_rollback.unit`、保持、`p2468`、`p2011` はそれぞれ6構成で実行成功。公開済みの正当なsourceを使った第27回の追加観測は補助資料に記録した。 [実行行の原ログ](job-log-excerpts.json) · [#2270の補助観測](../2270-readonly-baseline)
