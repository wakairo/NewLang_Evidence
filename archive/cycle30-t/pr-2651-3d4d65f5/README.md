# 第30回 #2651 固定候補の自然Full

固定HEAD `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b` と仮合成 `1926b15c68530afe8ccb77da2563173af6a28889` のtreeは `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。仮合成の両親は実main `e165edcdaee105632f821ff88d74baec78dddc5b`、固定HEADの順。11実行枠の原ログで実checkoutは `1926b15c68530afe8ccb77da2563173af6a28889` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2651) · [原ログ抜粋](job-log-excerpts.json)

`ci-full` は 11:18:58 UTCに付与。固定selectorのこの分岐はFullとprefix `[]` を返し、11枠の原ログで一致した。変更したテストのprefixは `p2557`。 CLI台帳の変更は7行で `heap-length-conditioned.nl`（exit 0）、`heap-length-selected.nl`（exit 0）、`nested-owner-loop-exits.nl`（exit 0）、`owner-distinct-return-tags.nl`（exit 0）、`owner-origin-result.nl`（exit 0）、`owner-rewrap-result.nl`（exit 0）、`single-owner-copy-sum.nl`（exit 0）。 [固定コードと変更パス](ci-observation.json) · [先行d7eeb9d9の最初のCI失敗](../pr-2651-d7eeb9d9-red)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52742892766](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766) | 13/13成功 | 12:25:09 | 2,494 | 14,916 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52742892863](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892863) | 3/3成功 | 12:01:59 | 1,104 | 1,239 |
| 必須2本 | 16/16成功 | 12:25:09 | 2,494 | 16,155 |

経過は 2026-12-30 11:43:35 UTCから最終job完了まで。runner秒は各jobの開始から完了までの和。必須2 runの最新attemptは1、16件のjob IDは固定個票と一致。厳格な必須8件の最新check IDはapp ID 15368に属し、同一HEADの実jobへ照合した。5集約のstep成功を確認し、そのうち5件は原ログの全lane receiptと分割digestも一致。 [最新チェック照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI合否と先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297029) | 369 | 3,054 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240296737) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297136) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297299) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297178) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297146) | 1,480 | 3,054 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297301) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892863/job/163240297408) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892863/job/163240296852) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240296971) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892766/job/163240297149) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログで実行成功した。 [CTestとCLI台帳の原ログ抜粋](job-log-excerpts.json)

早期チェックと6構成の選択試行。 [52742892689](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892689) （success 2） · [52742892676](https://github.com/wakairo/NewLang_Compiler/actions/runs/52742892676) （cancelled 1、success 5）
