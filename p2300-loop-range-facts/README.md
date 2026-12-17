# Track P #2300 · ループ carry の区間照会

保護 main `2f55d52a77a15412ea9254783a0d17c20560482f`、tree `34f08858c1be3258941ff87b6ebe453b55ae77b8`、Pank Minus 0.8 §§5.2、5.4、27.5–9、27.11、34.7、34.9。`ACTUAL.json` と `FIRST.json` は Issue の個別 GET。`first/` と `comparisons/adopted/` に原本・予測・実コマンド・原出力を収録。最初の除算単独は CHECK／C17 3／3、`USIZE-DIVISION-NONZERO`。既存減算および反復内のガードで閉じる除算を基点対照にした。[Issue #2300](https://github.com/wakairo/NewLang_Compiler/issues/2300)

## 証明と値域照会

既存の単一 active loop 入口で、実初期値と同一 target の到達 Continue が保つ一つの `usize` 下限を発行する。CHECK の最小十分な要求探索は区間の狭まりに対して単調で、回数は `size_t` 幅で有界。閉包の再検査は既存の出口候補を用いる。既知定数と同等の Copy で区間上の到達性を正確に決められる範囲を契約とし、候補依存の一般的な transfer や複数 carry の相関は証明範囲外とした。`constant-exit-matrix.tsv` の 400 行はその有限モデルと照合。202 件の成立、198 件の拒否と出力保全。

減算と `usize` 除算は字句範囲、評価済みの値、同じ body の fresh carry への Copy 来歴を区間前提に渡す。C17 は既存の owned world と実 slot・初期値・Continue を再照合してから使う。既存の貸出と loop の入口、Bool 結果側の backend 境界、別 slot・別 world での拒否を測定。選択済みの独立 Copy の貸出内外で GCC／Clang の native が旧値1、更新値42、隣接値7となり、基点の生成Cと byte 一致した。P2287 の既存70入力では2件で診断が到達 Continue の `P14-CONTINUE-RANGE` に移り、CHECK／C17 3／3、標準出力0 B、名前付き出力の保全を維持した。

## 案Aと再資格化

案Aは私有初版 `f3ce6175760c66e21f8a2fad495d7a92621506ca` を別サブエージェントがコード先行で確認。公開の source-fragment CHECK で、既に選択された普通の loop にも関数本体条件が先に効いていた。`fragment-profile/` は基点と初版の実測。修復は共通照会を先に適用し、関数本体条件を既存の除外照会に置く。修復後の固定版 `f644a3091f61eb86aaf3b7a168ba25eb65d6d09d` では同じ除算に owned 下限3が発行され、到達 `Continue(0)` は拒否される。初回所見と修復後の再読・観測は `internal-review/`。これは P 内部の確認。[更新済み P メモ](https://github.com/wakairo/NewLang_Evidence/blob/24c762f09fc96aa32f1dac39ba0938d7824f49c5/TRACK_P_MEMO.md)

`frozen-production-siblings/` は production 固定後に書いた入力。反転した比較・2番目の carry・普通の値渡し helper・初期値と Continue の不変 Copy を strict GCC／Clang O0/O2 で確認した。実結果は19。`repaired-production-delta.diff` は空。別のコード先行対照では block Copy 経由と複数候補探索で結果9と18を観測。終端 IF の外側に束縛を残す C17 境界や商を Continue に返す未対応 transfer は `internal-review/probe.log` に記録した。

OOM sweep は登録327点、実 CHECK 279点、名前付き出力670点を確認した。通常全件の初回セットアップでは、初版から残っていた P1227 の出力名が衝突した。`final-qualification-setup-first/` に初回ログと衝突元を保持し、同じ固定版で隔離後に全件を測った。`final-ctest-*` に最終通常の inventory・実測、`address-*` と `undefined-*` に ASan/LSan・UBSan の関連セットを収録。LLVM 有りの実行は自然 CI に委ねる。公開 pin と CI identity は `public-pin.json` と `public-ci.json`。
