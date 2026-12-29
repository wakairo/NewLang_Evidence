# 第25回 #2638 初回openedの通常PR CI

診断PRの初回HEADは `f315261a9081cb2e635f585e0483ab13034d4916`、基点は `34a0c9efbb37f42fcb3c612f00dcac343d179876`。実checkout `58df5cda93787b2429db2382770abf403b67abce` はその順に両版を親とし、tree `d3d91f23c9627a7f4dada7d78b6376625c790899` は候補と一致した。2026-12-29 14:29:27 UTCに両workflowを作成。原ログの11 workerは同じcheckout、通常PR範囲、prefix `integration`・`p2362`・`p2584`。その後14:29:35に `ci-full` ラベルを付与し、同HEADで再開したことは別のrunとして扱う。 [PR #2638](https://github.com/wakairo/NewLang_Compiler/pull/2638) · [原ログとjob個票](opened-ci-and-raw.json)

| 初回opened run | 成功 | 失敗 | UTC完了 | 経過秒 | runner秒 |
| --- | ---: | ---: | --- | ---: | ---: |
| [Compiler validation 52541629973](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541629973) | 6 | 7 | 14:40:28 | 661 | 4,057 |
| [Production 52541629902](https://github.com/wakairo/NewLang_Compiler/actions/runs/52541629902) | 3 | 0 | 14:33:42 | 255 | 189 |
| 必須2本 | 9 | 7 | 14:40:28 | 661 | 4,246 |

必須8件のうち3件成功・5件失敗。物理jobの失敗は、GCCの `p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration`、UBSan u1とASan a1の `p2524_checked_calls.integration`、および集約4件。両登録でCHECK終了3とstdout空が実測され、診断へ加わった助言2行が既存のstderr完全一致または1行の期待に掛かった。最初の `p1968` 失敗は14:31:34.6408999 UTC。 [失敗行と診断の抜粋](opened-ci-and-raw.json)
