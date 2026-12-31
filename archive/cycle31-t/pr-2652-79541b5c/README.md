# #2652の自然PR Full

HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9` と実main `677dd17f97d34cbd6e2dc51e4d7571594906e103` のPR。仮合成の実checkoutは `5423ab0e51cc399dcfa726f8e82c604b9d3fcf37` (11枠)、treeは `f2c2673a3668f1a3439213428634b4323179c8fb`。GitHubの元job原文で、11枠の実checkout、`Full`、指定prefix `[]` を確認した。両runの最新attemptに対応する必須8/8・実16/16が成功。 [Compiler validation 52889315092](https://github.com/wakairo/NewLang_Compiler/actions/runs/52889315092) · [Production 52889314964](https://github.com/wakairo/NewLang_Compiler/actions/runs/52889314964)

`ci-full` を付けた後の自然 `pull_request/reopened` で起動した2 runを使用した。同じHEADの先行PR 52888869683 / 52888869621は標準PR範囲の記録。`p2557_holding.integration` は ASan a3, Clang, GCC, GCC Release, Production f1, UBSan u1 で実行成功し、GCC / ASan a1は取得済み `.nl` 3,054入力比較も完了した。ProductionはLLVMなしのCHECKとC17/native参照の範囲。

完了は 2026-12-31T03:22:28+00:00。起動から最終ジョブの完了まで 1,913秒、実16ジョブの合計は 15,038 runner秒。

| 実行枠 | 実checkout短縮 | 選択CTest成功件数 |
| --- | --- | ---: |
| ASan a1 | `5423ab0e51cc` | 369 |
| ASan a2 | `5423ab0e51cc` | 370 |
| ASan a3 | `5423ab0e51cc` | 369 |
| ASan a4 | `5423ab0e51cc` | 369 |
| Clang | `5423ab0e51cc` | 1,480 |
| GCC | `5423ab0e51cc` | 1,480 |
| GCC Release | `5423ab0e51cc` | 1,480 |
| Production f1 | `5423ab0e51cc` | 739 |
| Production f2 | `5423ab0e51cc` | 740 |
| UBSan u1 | `5423ab0e51cc` | 737 |
| UBSan u2 | `5423ab0e51cc` | 737 |

各集約の元ログで配下の全枠が成功し、集約内で分割計画が一致した。ASan、UBSan、Productionでは枠ごとの成功件数を合計し、系列ごとの全登録数と照合した。

| 集約 | 配下の枠 | 分割計画SHA-256短縮 |
| --- | --- | --- |
| ASan Heavy | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light A | a1, a2, a3, a4 | `63e426fd8f43` |
| ASan Light B | a1, a2, a3, a4 | `63e426fd8f43` |
| Production CHECK + C17/native reference (NO LLVM; PARTIAL) | f1, f2 | `37ff5e49cb3f` |
| UBSan | u1, u2 | `ccfddefb84a8` |

`ci-observation.json` に採用対象のrun、job、必須チェックとbranch rules、`job-log-excerpts.json` に根拠の元ログ行を収めた。`python3 verify.py .` で保存内容と照合結果を再検証できる。
