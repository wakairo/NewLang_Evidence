# 第27回 #2646 固定候補の自然PR Full

固定HEAD `bc90d7298356e26e661d9466eb6b0ff45b76599b`、base `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、仮合成 `56b8770fbad0f81244897f0cd599f5009ef5adcf` の両親はbase、HEADの順。仮合成とHEADのtreeは `c94114372613d82ad88185c84c66e8fced68aafb`。変更された2つの `.github/workflows/` ファイルはFull選択の対象で、変更テストprefixは `p2557`。11実行枠の原ログにある実checkoutをGitオブジェクトへ照合した結果は `56b8770fbad0f81244897f0cd599f5009ef5adcf` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2646) · [原ログ抜粋](job-log-excerpts.json)

固定実装版 `557e84431a1cc651b0e451183433fa53c7e5d4ed` と比較し、ソース、ヘッダ、テスト、CLI台帳、CMakeのtree/blobがそれぞれ完全一致。候補に加わった差はworkflow 2本、README、文書4本。2本のworkflowとscope selectorは事前に照合した `21ac527b11c4b1f33eeb5c9d838924b2ca8f25d1` のblobと同じ。 [対象パスとGitオブジェクト](ci-observation.json)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52686493842](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842) | 13/13成功 | 06:01:30 | 2,208 | 14,924 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52686493826](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493826) | 3/3成功 | 05:34:12 | 570 | 1,090 |
| 必須2本 | 16/16成功 | 06:01:30 | 2,208 | 16,014 |

経過秒は2026-12-30 05:24:42 UTCのrun作成から最終job完了まで。runner秒は各jobの開始から完了までの和。app ID 15368の厳格な必須8件は固定HEADで成功し、最新check IDはすべて上の2 runの実jobに一致。記録時の実mainも固定baseだった。5つの集約jobは同じ分割の全receiptを検証するstepまで成功。 [採用直前の照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI台帳の合否・先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757966) | 369 | 3,042 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757950) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052758024) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757635) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757940) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757924) | 1,480 | 3,042 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052758083) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493826/job/163052757644) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493826/job/163052758077) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757994) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493842/job/163052757908) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログに実行成功行がある。CLI台帳の追加行は `tests/p2557/holding/unentered-old-value.nl`、期待exit 0。 [実行行と台帳の原ログ抜粋](job-log-excerpts.json)

早期チェックと6構成の選択試行は参考。 [52686493855](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493855) （success 2） · [52686493851](https://github.com/wakairo/NewLang_Compiler/actions/runs/52686493851) （cancelled 1、success 5）
