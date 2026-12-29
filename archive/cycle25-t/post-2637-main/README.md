# 第25回 #2637 採用後のmain Full

診断限定PR #2637 は2026-12-29 13:29:35 UTCに実main `34a0c9efbb37f42fcb3c612f00dcac343d179876` に採用された。第一親は `50d290adcf5f10e3f7ff2edcc987322e85f63063`、第二親は候補HEAD `4dac60902390753b7f849ae7de9b5469df0d7411`。tree `7d7e0994218edb8cb1ee31578cef103c4e50c35b` は候補と一致し、ファイル比較の差分は0件。採用後のGit transportでもこのmainを確認した。 [PR #2637](https://github.com/wakairo/NewLang_Compiler/pull/2637) · [採用前の固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/6e5d804eb35c525e31382d3d4ed6c8bb993c5e01/archive/cycle25-t/pr-2637)

| 自然push run（初回） | job成功 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | --- | ---: | ---: |
| [Compiler validation 52530984911](https://github.com/wakairo/NewLang_Compiler/actions/runs/52530984911) | 13/13 | 14:04:25 | 2,086 | 14,433 |
| [Production 52530985007](https://github.com/wakairo/NewLang_Compiler/actions/runs/52530985007) | 3/3 | 13:43:14 | 815 | 1,346 |
| 必須2本 | 16/16 | 14:04:25 | 2,086 | 15,779 |

起点は2026-12-29 13:29:39 UTC。経過はrun作成から最終jobまで、runner秒は各job開始から終了までの和。必須8件はすべて成功し、app ID 15368と固定runの実job IDを照合した。範囲を決めた11 workerの原ログはすべて実main checkout、Full、prefix `[]`。 [jobとcheckの個票](ci-observation.json)

`p2557_owner_continue.integration` はGCC、GCC Release、Clang、UBSan u2、ASan a2、Production f2の6構成で実行成功した。同じ6構成で `p2362_arithmetic_call_diagnostic.integration` も実行成功。GCCとASan a1のCLI台帳は各3,030件、Productionの2分割は各739件が成功した。 [原ログの抜粋](job-log-excerpts.json)
