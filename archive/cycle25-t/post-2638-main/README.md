# 第25回 #2638 修正版の採用後main

診断PR #2638 は2026-12-29 15:26:13 UTCに実main `a79088160aa7c3b5d5674a97aef67394b9771148` に採用された。第一親は `34a0c9efbb37f42fcb3c612f00dcac343d179876`、第二親は修正版 `ace7637467a38f48fc140425307bb3d35ca711cb`。tree `8021bcf0316e9b8bdb43508a29f555e24e5536a5` は修正版と一致し、ファイル比較は差分0件。Git transportでも実mainを照合した。 [PR #2638](https://github.com/wakairo/NewLang_Compiler/pull/2638) · [採用前の修正版Full](https://github.com/wakairo/NewLang_Evidence/tree/9548dbb2aea33dbbe770d5c35fb01dbd3ec749c2/archive/cycle25-t/pr-2638-ace763)

| 自然push run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52552194335](https://github.com/wakairo/NewLang_Compiler/actions/runs/52552194335) | 13/13 | 16:01:06 | 2,090 | 14,479 |
| [Production 52552194508](https://github.com/wakairo/NewLang_Compiler/actions/runs/52552194508) | 3/3 | 15:38:09 | 713 | 1,256 |
| 必須2本 | 16/16 | 16:01:06 | 2,090 | 15,735 |

起点は2026-12-29 15:26:16 UTC。経過はrun作成から最終job完了まで、runner秒は各job開始から終了までの和。必須8件はapp ID 15368、対象push SHA、固定runの実job IDで照合し、すべて成功した。範囲を決めた11 workerの原ログは実main checkout、Full、prefix `[]`。 [jobとcheckの個票](ci-observation.json)

先行候補の失敗登録 `p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration` は、GCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2の6構成で実行成功。 `p1654_native_scope.unit` と `p1738_guarded_scoped_helper_native.integration`、`p2362`、`p2584` のspelling／more findingsも各6構成で実行成功した。Productionは各739件、GCCとASan a1のCLI台帳は各3,030件が成功した。 [原ログの抜粋](job-log-excerpts.json)
