# 第28回 #2648 正式PRの自然Full

固定HEAD `a7dc21b74e6f49f0b452017469c533a5fdce7d38` と仮合成 `dfcb05142c04f5a111fe29138174342a20537084` のtreeは `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。仮合成の両親は実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、固定HEADの順。11実行枠の原ログで実checkoutは `dfcb05142c04f5a111fe29138174342a20537084` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2648) · [原ログ抜粋](job-log-excerpts.json)

`ci-full` は 07:32:24 UTCに付与。固定selectorのこの分岐はFullとprefix `[]` を返し、11枠の原ログで一致した。変更したテストのprefixは `p2557`。両workflowとselectorは基線と同一。台帳に追加した `tests/p2557/holding/unentered-owner-call.nl` の期待exitは `0`。 [固定コードと変更5パス](ci-observation.json)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52703801103](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103) | 13/13成功 | 08:06:37 | 2,051 | 14,791 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52703801039](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801039) | 3/3成功 | 07:47:33 | 907 | 1,631 |
| 必須2本 | 16/16成功 | 08:06:37 | 2,051 | 16,422 |

経過は 2026-12-30 07:32:26 UTCから最終job完了まで。runner秒は各jobの開始から完了までの和。必須2 runの最新attemptは1、16件のjob IDは固定個票と一致。厳格な必須8件の最新check IDはapp ID 15368に属し、同一HEADの実jobへ照合した。5集約のstep成功を確認し、そのうち5件は原ログの全lane receiptと分割digestも一致。 [最新チェック照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI合否と先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295353) | 369 | 3,043 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295315) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295524) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109294954) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295495) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295522) | 1,480 | 3,043 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295200) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801039/job/163109295099) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801039/job/163109294741) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295278) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103/job/163109295325) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログで実行成功した。 [CTestとCLI台帳の原ログ抜粋](job-log-excerpts.json) · [Production先行記録](../pr-2648-production)

早期チェックと6構成の選択試行。 [52703800992](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703800992) （success 2） · [52703801041](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801041) （cancelled 1、success 5）
