# 第29回 #2649 固定候補の自然Full

固定HEAD `cb54bc2e02079c27c7b7181a78669ef9b1dd9b04` と仮合成 `efaffcac3391467e7829e4a757f07688c4848552` のtreeは `fde760d7d71591ac353a386f694ff3231fcb562c`。仮合成の両親は実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、固定HEADの順。11実行枠の原ログで実checkoutは `efaffcac3391467e7829e4a757f07688c4848552` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2649) · [原ログ抜粋](job-log-excerpts.json)

`ci-full` は 09:04:49 UTCに付与。固定selectorのこの分岐はFullとprefix `[]` を返し、11枠の原ログで一致した。変更したテストのprefixは `p2557`。両workflowとselectorは基線と同一。台帳の追加1件（`independent-owner-inputs.nl`）は期待exit 0。 [固定コードと変更パス](ci-observation.json)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52717526849](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849) | 13/13成功 | 09:38:37 | 2,025 | 13,784 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52717526831](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526831) | 3/3成功 | 09:20:08 | 916 | 1,549 |
| 必須2本 | 16/16成功 | 09:38:37 | 2,025 | 15,333 |

経過は 2026-12-30 09:04:52 UTCから最終job完了まで。runner秒は各jobの開始から完了までの和。必須2 runの最新attemptは1、16件のjob IDは固定個票と一致。厳格な必須8件の最新check IDはapp ID 15368に属し、同一HEADの実jobへ照合した。5集約のstep成功を確認し、そのうち5件は原ログの全lane receiptと分割digestも一致。 [最新チェック照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI合否と先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805672) | 369 | 3,044 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805798) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805895) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805927) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805914) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805816) | 1,480 | 3,044 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805884) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526831/job/163154804747) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526831/job/163154805180) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805235) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526849/job/163154805770) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログで実行成功した。 [CTestとCLI台帳の原ログ抜粋](job-log-excerpts.json)

早期チェックと6構成の選択試行。 [52717526889](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526889) （success 2） · [52717526794](https://github.com/wakairo/NewLang_Compiler/actions/runs/52717526794) （cancelled 1、success 5）
