# 第27回 #2647 固定候補の自然PR Full

固定HEAD `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9`、base `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`、仮合成 `19a22e0646d1f564bb470a981bfaecb74e702161` の両親はbase、HEADの順。仮合成とHEADのtreeは `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。変更された2つの `.github/workflows/` ファイルはFull選択の対象で、変更テストprefixは `p2557`。11実行枠の原ログにある実checkoutをGitオブジェクトへ照合した結果は `19a22e0646d1f564bb470a981bfaecb74e702161` × 11。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2647) · [原ログ抜粋](job-log-excerpts.json)

固定実装版 `3e45dffa958d2db893b1f6a4554e1435d24bbeea` と比較し、ソース、ヘッダ、テスト、CLI台帳、CMakeのtree/blobがそれぞれ完全一致。候補に加わった差はworkflow 2本、README、文書4本。2本のworkflowとscope selectorは事前に照合した `21ac527b11c4b1f33eeb5c9d838924b2ca8f25d1` のblobと同じ。 [対象パスとGitオブジェクト](ci-observation.json)

前候補 #2646 の固定HEAD `bc90d7298356e26e661d9466eb6b0ff45b76599b` は祖先。両候補の差は `docs/NewLang_v0_Completion_Design.md`、`src/semantic_check.c`、`tests/p2557/holding.py`、`tests/p2557/holding/mixed-owner-return.pank`。 [前候補](../pr-2646)

| 自然pull_request run（初回） | job結果 | UTC完了 | 経過秒 | runner秒 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation 52688781357](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357) | 13/13成功 | 06:19:35 | 2,235 | 14,303 |
| [Compiler frontend/C17 reference (NO LLVM; PARTIAL) 52688781391](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781391) | 3/3成功 | 05:55:34 | 794 | 1,434 |
| 必須2本 | 16/16成功 | 06:19:35 | 2,235 | 15,737 |

経過秒は2026-12-30 05:42:20 UTCのrun作成から最終job完了まで。runner秒は各jobの開始から完了までの和。app ID 15368の厳格な必須8件は固定HEADで成功し、最新check IDはすべて上の2 runの実jobに一致。記録時の実mainも固定baseだった。5つの集約jobは同じ分割の全receiptを検証するstepまで成功。 [採用直前の照合](latest-required-gate.json) · [実job記録](ci-observation.json)

| Full実行枠 | CTest成功件数 | CLI台帳の合否・先頭診断 |
| --- | ---: | ---: |
| [ASan a1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249522) | 369 | 3,042 |
| [ASan a2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249511) | 370 | — |
| [ASan a3](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249598) | 369 | — |
| [ASan a4](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249401) | 369 | — |
| [Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249647) | 1,480 | — |
| [GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249577) | 1,480 | 3,042 |
| [GCC Release](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249619) | 1,480 | — |
| [Production f1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781391/job/163060249446) | 739 | — |
| [Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781391/job/163060249721) | 740 | — |
| [UBSan u1](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249661) | 737 | — |
| [UBSan u2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781357/job/163060249631) | 737 | — |

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 の原ログに実行成功行がある。CLI台帳の追加行は `tests/p2557/holding/unentered-old-value.nl`、期待exit 0。 [実行行と台帳の原ログ抜粋](job-log-excerpts.json)

追加の `mixed-owner-return.pank` は上記CTest登録のドライバで呼ばれる。 [固定ドライバ](https://github.com/wakairo/NewLang_Compiler/blob/69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9/tests/p2557/holding.py#L353)

早期チェックと6構成の選択試行は参考。 [52688781389](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781389) （success 2） · [52688781378](https://github.com/wakairo/NewLang_Compiler/actions/runs/52688781378) （cancelled 1、success 5）
