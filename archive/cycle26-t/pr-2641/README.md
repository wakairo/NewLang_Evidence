# 第26回 #2641 READMEの通常PR CI

固定HEAD `d44c723946d733950235b88b37ca120c0f669e7e` と実main `569d7452c85284e4d437b567eda9417f9938abb8` を、実checkout `a6d8c333d86eb2a72dadd5cd2d65a310f329d066` の親と照合した。tree `a42250ab673f988b7987e0cd8bfa0fdf0100de6d` は候補HEADと一致する。変更は `README.md` と `docs/NewLang_Compiler_Build.md` の2パス。 [PR #2641](https://github.com/wakairo/NewLang_Compiler/pull/2641) · [第26回への提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8206357284)

| 自然run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | --- | ---: | ---: |
| [Compiler validation 52658989899](https://github.com/wakairo/NewLang_Compiler/actions/runs/52658989899) | 13/13成功 | 02:11:34 | 742 | 3,820 |
| [Production 52658989898](https://github.com/wakairo/NewLang_Compiler/actions/runs/52658989898) | 3/3成功 | 02:01:29 | 137 | 208 |
| 必須2本 | 16/16成功 | 02:11:34 | 742 | 4,028 |
| [早期 52658989901](https://github.com/wakairo/NewLang_Compiler/actions/runs/52658989901) | 2/2成功 | 02:03:18 | 246 | 372 |

作成は2026-12-30 01:59:12 UTC。経過はrun作成から最後のjob完了まで、runner秒は各job開始から完了までの和。11実行枠の原ログは `a6d8c333`、通常PR、prefix `[]`。02:12:49 UTCにapp ID 15368の最新必須8件が同HEADの成功job IDとすべて一致した。必須外の早期2枠も同じ実checkoutで成功した。 [jobとcheckの個票](ci-observation.json) · [最新必須check](latest-required-gate.json)

Production f1で `cli.check_source`、f2で `p2567_values.integration` を各1件実行し成功した。GCCは943件、ASan a2は275件が成功。GCCとASan a1のCLI台帳は各3,041件成功した。 [実行行の原ログ](job-log-excerpts.json)
