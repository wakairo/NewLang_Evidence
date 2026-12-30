# 第29回 #2650 固定候補の自然Full

固定HEAD `17039ebb6c7d59b8919886713a9f2e3962786353` と仮合成 `a721f0dc9668b68803ef244d36d7e27620014491` のtreeは `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。仮合成の両親は実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、固定HEADの順。11実行枠の原ログで実checkoutは `a721f0dc9668b68803ef244d36d7e27620014491` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2650) · [原ログ抜粋](job-log-excerpts.json)

`ci-full` は 09:12:49 UTCに付与。固定selectorのこの分岐はFullとprefix `[]` を返し、11枠の原ログで一致した。変更したテストのprefixは `p2557`。両workflowとselectorは基線と同一。台帳の追加4件（`independent-owner-copy-result.nl`、`independent-owner-inputs.nl`、`owner-loop-exit-break.nl`、`owner-loop-exit-return.nl`）は期待exit 0。 [固定コードと変更パス](ci-observation.json)

先行 #2649 の `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04` は本HEADの祖先。先行からの差は10パス。 [先行候補の証拠](../pr-2649)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52719099262](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262) | 13/13成功 | 09:53:24 | 2,324 | 12,909 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52719099252](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099252) | 3/3成功 | 09:29:02 | 862 | 1,029 |
| 必須2本 | 16/16成功 | 09:53:24 | 2,324 | 13,938 |

経過は 2026-12-30 09:14:40 UTCから最終job完了まで。runner秒は各jobの開始から完了までの和。必須2 runの最新attemptは1、16件のjob IDは固定個票と一致。厳格な必須8件の最新check IDはapp ID 15368に属し、同一HEADの実jobへ照合した。5集約のstep成功を確認し、そのうち5件は原ログの全lane receiptと分割digestも一致。 [最新チェック照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI合否と先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160070866) | 369 | 3,047 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160071301) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160071081) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160070303) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160070722) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160071139) | 1,480 | 3,047 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160071096) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099252/job/163160070856) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099252/job/163160070269) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160070746) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099262/job/163160070887) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログで実行成功した。 [CTestとCLI台帳の原ログ抜粋](job-log-excerpts.json)

早期チェックと6構成の選択試行。 [52719099284](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099284) （success 2） · [52719099283](https://github.com/wakairo/NewLang_Compiler/actions/runs/52719099283) （cancelled 1、success 5）
