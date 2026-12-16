# Track P #2297 · 単一 usize carry の下限候補

C CHANGES REQUIRED 7769642593 の修復。Pank Minus 0.8 §§27.5–27.9、27.11、34.9。保護 main は `c6ff814902310d1c22f786c1105f7122059e8738`、Draft #2298 の元 HEAD は `ee596c6886d90ae1f7b337517bd1441cd26e0723`、元 tree は `32780867bc660c5b1fed146f55d7351cb23f7d77`。[修正指示](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7769642593) · [第3版の Evidence](https://github.com/wakairo/NewLang_Evidence/tree/3b019001c1a3a7c73a45656f0ef0dd46a5b61180/p2297-required-lower)

## 初回測定と閉包の変更

C 原本は `cases/c-required-single-carry.pank`（520 B、SHA-256 `2606dfe7ec60eda76830e092b8c5a1e18c3d28154c392bff0960fac40994a418`）。元 HEAD は CHECK／C17 発行要求 3／3、`P14-CONTINUE-RANGE`、標準出力 0 B、既存ファイルと未作成先を保全。右辺を 3 にした対照は native 結果 0、反復内の明示 assert 対照は native 結果 1。初回のコマンドと原出力を `comparisons/` に保全した。[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7769673372) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7769774631)

旧版は 8 → 5 の後で、値 3 を運ぶ到達 Continue を再確認する候補を失っていた。入口と最初の弱化で閉じる既存の証明を先に確認し、失敗時は減算が必要とする下限で、各 Continue の実引数の値域の下端を個別に集める。得た候補ごとに到達辺を計算し直し、実初期値と全到達 Continue で閉じた候補だけを CHECK から渡す。候補探索の上限は checked な終了辺の数で決まる。C17 は既存の再検証で発行の可否を決める。

| 固定対照 | 最終結果 |
| --- | --- |
| 単一 carry 8 → 5 → 3、減算の要求は下限 2 | 公開 fragment CHECK と owned が下限 3 を確認。strict C17 GCC/Clang O0/O2 の native 結果 1、実減算 3 回。 |
| 不変 Copy、Continue の値を名前付きブロックで渡す形 | CHECK・owned・C17 と native で同じ結果。 |
| 8 段の定数 Continue、式を使う減少 Continue | 定数列は結果 1・実減算 9 回。初期値 11 の減少例は結果 1・実減算 17 回。初期値 1,000,000,007 の対照は CHECK/C17 の所要時間を比較した。 |
| 到達 Continue の実値 1、ガード境界を変えて新たに到達する負例 | CHECK／発行要求 3／3、stdout 0 B、既存出力と不存在先を保全。 |
| Bool Break、複数 slot と混在の境界 | Bool の正例は CHECK 成功、C17 発行 4 `V1-BACKEND-UNSUPPORTED` と出力保全。Bool の負例と混在の既存拒否を確認。 |

定数 Continue の独立オラクルは 108 件で一致（成立 72 件、静的拒否と出力保全 36 件）。GCC/Clang 各 30 正例、22 拒否・出力保全、既存 fragment 4 件。追加の公開 fragment 11 件は proof 下限と負例の context／owner 保全を確認。新しい rollback と名前付き出力の登録を含め、OOM の登録 663 点、実 CHECK 607 点、名前付き出力 1,350 点で保全と回復を確認した。

## 資格化記録

`final-tree-pin.txt` に候補の親・tree・差分、`public-pin.json` と `public-ci.json` に公開照合を記録。通常 frontend/C17 は全 1,546 件、ASan/LSan と UBSan は関連の各 17 件が通過した。並走時の ASan 初回では既存 P2290 が 90 秒でタイムアウトした。初回は `address-ctest-first.log` と `address-ctest-detail-first.log`。上限と試験を維持した再測定では 17 件が通過した。同じ ASan 構成で旧 `control.c` を使う比較は 31.838 秒／33.08 秒で、P2290 の標準出力が一致した。証拠は `address-ctest.log` と `asan-comparison/` に保存した。LLVM 付き matrix は自然 CI へ引き渡した。
