## P REPAIR FIRST · #2348 Early の3件

凍結基点 `2b76722` と公開 `033139e` の同じ source を比較。両 Early の原結果は 82/85 で同じ3件。以下の原本・旧期待と初回ログを保全しました。

| 対照 | 基点 → 公開候補 | 判定と実測 |
|---|---|---|
| p1123 `07-extra-source-continue`（`8162a466…`） | CHECK 3／C17 3 のまま。P14 → `P6-JOIN-PRECISION` | exact frame の入口を越えた後、Break の書込み後状態の合流で拒否。通常 C17 は無出力、既存の名前付き出力の内容・inode・mtime と未作成先を両版で保全。現行試験では P6 を確認する。 |
| p1158 `82-extra-return-control`（`95b9240e…`） | CHECK 0、C17 4 → 0 | 戻り値16、正常側で旧値109、更新182、兄弟37、書込み1。比較境界だけを変えた Return 側では書込み0、元37／109。 |
| p1152 `82-different-child-control`（`62876379…`） | CHECK 0、C17 4 → 0 | 戻り値14、旧値66、更新137、兄弟192、書込み1。比較境界だけを変えた別腕では旧値192、元66、隣接フィールド更新23、書込み1。 |

両正例は、変更されない Copy 積を scalar loop の前に置くと旧 C17 が拒否し、同じ初期化を loop 直後に移すだけで旧 C17 も成功します。#2348 の exact frame でこの制約が外れました。後段は選択済み §17.1 の実 field 貸出・置換、§27.4 の通常 IF と §27.9 の Return。新しい権限や合流を要さず、凍結原本と比較だけを変えた兄弟について、生成 C と出力先の一致、strict GCC/Clang O0/O2、元・実更新先・旧値・隣接値・書込み回数を確認しました。

現行 projection にこの3件を配線し、凍結 oracle・過去ドライバ・golden/native 原本を保存します。既存の残りの拒否・正例・出力保全も3スイートで再実行し、案Aで固定修正版を照合します。 [REPAIR ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2343#issuecomment-7866109010) · [C 補記](https://github.com/wakairo/NewLang_Compiler/issues/2343#issuecomment-7866084484) · [Early 原ログ](https://github.com/wakairo/NewLang_Compiler/actions/runs/50480096353)
