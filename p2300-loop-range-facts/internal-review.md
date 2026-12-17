# 案A · P 内部コード先行レビュー

初版 `f3ce6175760c66e21f8a2fad495d7a92621506ca` と保護 main `2f55d52a77a15412ea9254783a0d17c20560482f` の production 差分、発行と照会を担当の別サブエージェントが読んだ。コード所見の提出後に試験・独自入力を照合した。試験と採否を担当する独立 F/R の資料は扱っていない。

共通の区間は同じ body と Copy 由来、実 slot で限定される。CHECK は実初期値と全同一 target Continue を閉じてから発行し、C17 は owned header と exit の照合後に同じ述語を使う。通常入口は非貸出・非割当・単一 active loop の既存スカラー資格を維持する。`replay_body` はノード表現と順序付き Continue を選ぶ。`!check->loop` は既存の変換・専用算術・所有選択に残る。

初回指摘は `src/semantic_check.c` の、関数本体条件が `nl_semantic_check_source_fragment` にも適用される問題。実測では同じ source fragment の減算が owned lower 3、除算が拒否。`fragment-profile/` に保護 main と初版の入力、出力を保全した。固定修復 `f644a3091f61eb86aaf3b7a168ba25eb65d6d09d`、tree `e89853007a9cd25586f6de2e9c5c7cbc0ce91176` を再確認。既存の関数本体条件を従来の除外照会に適用し、共通区間は既存の普通の loop 入口で使用する。

最終所見（2026-12-17 03:26 UTC）に重大な未解決事項はなかった。別入力で block Copy、異なる slot、式から初期化した carry、最初の弱化を超える候補を通し、native の実値9と18を確認した。ゼロの入口と到達 Continue、通常 loop 外の公開 fragment の未証明除算、loan 内の未証明除算は既存境界に沿って拒否された。終端する入れ子 IF のローカル保持には基点から C17 制限があり、Continue の actual に商を置く transfer には既存の区間計算が及ばない。独自入力と比較ログは `internal-review/` に収録した。
