# #2656の自然PR Full

固定HEAD `70a2ebe68041662039d129723578845e6eb7a626` と実main `9f28497f0b37a52d7af1ddf74085bb57521ac3e1` のPR。`ci-full` 付与後の自然 `pull_request/synchronize` で起動した2 runを使用した。先行PR 52893612301 / 52893612297 / 52893847539 / 52893847572 / 52896203809 / 52896203788 は別記録。 初回のProduction 2枠の元ログもFull・prefix `[]` だった。両枠は選択CTestの完了前に取消された。

実checkoutは `218b06da80230b9f51f5f8fd534b83c480508e6c` (11枠)、treeは `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。GitHubの元job原文で、11枠の実checkout、`Full`、指定prefix `[]` を確認した。両runの最新attemptに対応する必須8/8・実16/16が成功。 [Compiler validation 52896693289](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693289) · [Production 52896693218](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693218)

`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で実行成功し、GCC / ASan a1は追跡 `.nl` 3,055入力の比較も完了した。ProductionはLLVMなしのCHECKとC17/native参照の範囲。 `p2557_after_calls.integration` は ASan a2, Clang, GCC, GCC Release, Production f2, UBSan u2 で実行成功した。

完了は 2026-12-31T04:27:12+00:00。起動から最終ジョブの完了まで 2,241秒、実16ジョブの合計は 15,527 runner秒。

| 実行枠 | 実checkout短縮 | 選択CTest成功件数 |
| --- | --- | ---: |
| ASan a1 | `218b06da8023` | 369 |
| ASan a2 | `218b06da8023` | 370 |
| ASan a3 | `218b06da8023` | 369 |
| ASan a4 | `218b06da8023` | 369 |
| Clang | `218b06da8023` | 1,480 |
| GCC | `218b06da8023` | 1,480 |
| GCC Release | `218b06da8023` | 1,480 |
| Production f1 | `218b06da8023` | 739 |
| Production f2 | `218b06da8023` | 740 |
| UBSan u1 | `218b06da8023` | 737 |
| UBSan u2 | `218b06da8023` | 737 |

各集約の元ログで配下の全枠が成功し、集約内で分割計画が一致した。ASan、UBSan、Productionでは枠ごとの成功件数を合計し、系列ごとの全登録数と照合した。

| 集約 | 配下の枠 | 分割計画SHA-256短縮 |
| --- | --- | --- |
| ASan Heavy | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light A | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light B | a1, a2, a3, a4 | `63e426fd8f43` |
| Production CHECK + C17/native reference (NO LLVM; PARTIAL) | f1, f2 | `37ff5e49cb3f` |
| UBSan | u1, u2 | `ccfddefb84a8` |

`ci-observation.json` に採用対象のrun、job、必須チェックとbranch rules、`job-log-excerpts.json` に根拠の元ログ行を収めた。`python3 verify.py .` で保存内容と照合結果を再検証できる。
