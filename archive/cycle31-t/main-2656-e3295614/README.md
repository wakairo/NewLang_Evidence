# #2656採用後の自然main Full

採用したPR HEAD `70a2ebe68041662039d129723578845e6eb7a626` と実main基点 `9f28497f0b37a52d7af1ddf74085bb57521ac3e1` を親に持つ実main `e32956140c001e4dcfa0234479d8ddaab4a70ba9` の自然 `push` で起動した2 runを使用した。 [採用前のFull](https://github.com/wakairo/NewLang_Evidence/tree/1c2de32d6a08d319eb64c6fd89770d8477dd49d4/archive/cycle31-t/pr-2656-70a2ebe6)

実checkoutは `e32956140c001e4dcfa0234479d8ddaab4a70ba9` (11枠)、treeは `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。GitHubの元job原文で、11枠の実checkout、`Full`、指定prefix `[]` を確認した。両runの最新attemptに対応する必須8/8・実16/16が成功。 [Compiler validation 52901543420](https://github.com/wakairo/NewLang_Compiler/actions/runs/52901543420) · [Production 52901543373](https://github.com/wakairo/NewLang_Compiler/actions/runs/52901543373)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で実行成功し、GCC / ASan a1は追跡 `.nl` 3,055入力の比較も完了した。ProductionはLLVMなしのCHECKとC17/native参照の範囲。 `p2557_after_calls.integration` は ASan a2, Clang, GCC, GCC Release, Production f2, UBSan u2 で実行成功した。

完了は 2026-12-31T05:04:00+00:00。起動から最終ジョブの完了まで 2,106秒、実16ジョブの合計は 16,715 runner秒。

| 実行枠 | 実checkout短縮 | 選択CTest成功件数 |
| --- | --- | ---: |
| ASan a1 | `e32956140c00` | 369 |
| ASan a2 | `e32956140c00` | 370 |
| ASan a3 | `e32956140c00` | 369 |
| ASan a4 | `e32956140c00` | 369 |
| Clang | `e32956140c00` | 1,480 |
| GCC | `e32956140c00` | 1,480 |
| GCC Release | `e32956140c00` | 1,480 |
| Production f1 | `e32956140c00` | 739 |
| Production f2 | `e32956140c00` | 740 |
| UBSan u1 | `e32956140c00` | 737 |
| UBSan u2 | `e32956140c00` | 737 |

各集約の元ログで配下の全枠が成功し、集約内で分割計画が一致した。ASan、UBSan、Productionでは枠ごとの成功件数を合計し、系列ごとの全登録数と照合した。

| 集約 | 配下の枠 | 分割計画SHA-256短縮 |
| --- | --- | --- |
| ASan Heavy | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light A | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light B | a1, a2, a3, a4 | `63e426fd8f43` |
| Production CHECK + C17/native reference (NO LLVM; PARTIAL) | f1, f2 | `37ff5e49cb3f` |
| UBSan | u1, u2 | `ccfddefb84a8` |

## 採用前の任意Trial ASan

採用前の任意Trial ASanは750/750成功を出力し、選択stepとjobはその後 `cancelled` で終了した。採用前の必須ASan4枠はすべて成功した。 [任意Trial ASanの元ジョブ](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693227/job/163761458495)

`ci-observation.json` に採用対象のrun、job、必須チェックとbranch rules、`job-log-excerpts.json` に根拠の元ログ行を収めた。`python3 verify.py .` で保存内容と照合結果を再検証できる。
