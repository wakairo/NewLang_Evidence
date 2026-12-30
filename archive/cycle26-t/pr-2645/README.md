# 第26回 #2645 統合候補の採用前Full

固定HEAD `a11ae9768e69bd6bf6c2bd582bde9624d0c0af5d`／tree `02e6e31ea512f666b2e17df03bad03e519205e39`。実checkout `d00c4491e9dcedb3463ca759ebb022ffadd8f69d` は実main `d6cb9442ea4539baaeb803d6ced3c84cc545a6bd` と固定HEADを親に持ち、同じtree。#2644の固定HEADは祖先。独立Fの原本09審査版 `cbb8e8b079eebb548131360d2cd2d3d093bbd01b` からのファイル差分8件は文書のみで、実装と試験の内容が同じ。 [PR #2645](https://github.com/wakairo/NewLang_Compiler/pull/2645) · [原本09の独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8208175908) · [原本11の独立審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8207772430)

| 自然run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52666526080](https://github.com/wakairo/NewLang_Compiler/actions/runs/52666526080) | 13/13成功 | 03:29:26 | 2,122 | 14,305 |
| [Production 52666526020](https://github.com/wakairo/NewLang_Compiler/actions/runs/52666526020) | 3/3成功 | 03:10:21 | 977 | 1,215 |
| 必須2本 | 16/16成功 | 03:29:26 | 2,122 | 15,520 |
| [早期 52666526043](https://github.com/wakairo/NewLang_Compiler/actions/runs/52666526043) | 2/2成功 | 03:03:45 | 581 | 450 |

runは2026-12-30 02:54:04 UTCに作成。`.github/PULL_REQUEST_TEMPLATE.md` の変更でFullに入り、11実行枠の原ログは実checkout `d00c4491`、Full、prefix `[p2468,p2557]`。`ci-full` は02:54:12 UTC付与、03:07:36 UTCにReady。03:30:17 UTCの実main基点とlive合成refを再確認し、厳格ルールの必須8件はapp ID 15368の同HEADの最新checkと実job IDがすべて一致。必須外の早期も同じcheckout。経過は作成から最後のjob完了まで、runner秒は各job開始から完了までの和。 [個票](ci-observation.json) · [採用前の最新必須check](latest-required-gate.json)

`p2468_affine_sums.integration` と `p2557_holding.integration`、`p2011`、所有者ループ、所有者結果は各6構成で実行成功。GCCとASan a1のCLI台帳は各3,041件、Productionはf1が739件とf2が740件で成功した。 [実行行の原ログ](job-log-excerpts.json)

基点の実mainは採用後Fullを完了している。先行3候補のProductionと早期は成功し、validationの旧3本は途中結果を採録後に取消した。 [基点の実main Full](https://github.com/wakairo/NewLang_Evidence/tree/a5de9dc322d20454670fb439902801e8111e07b8/archive/cycle26-t/post-2641-main) · [先行3候補の記録](https://github.com/wakairo/NewLang_Evidence/tree/cb17d0bd88d2878ca9968cca72a076783161e67a/archive/cycle26-t/superseded-before-2645)
