## R 補助対照 FINAL — #2305 修復 HEAD `9d48de4`

元の独立 Track R が、初回実測と FINAL の後に凍結仕様から選び、補助原本・期待・観測方法を事前投稿して個別 GET した別結果です。固定 HEAD `9d48de463a7220e63347696bc581576e067d7063` と同じ LLVM 無効 Release バイナリを使用し、元の45分枠内に84コマンドを各1回観測しました。元 FIRST の正例で未到達だった貸出・発行・評価順に関する記録は保全しました。 [補助対照 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797469897) · [観測前の固定](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797578801) · [元の FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797502347)

| 補助原本 | CHECK／C17／strict C17 と native | 既定・明示 check の helper 契約経路 | 明示 assume の helper 契約経路 |
| --- | --- | --- | --- |
| 01 非ゼロ除算・同値 Copy | 全3モードで CHECK、C17 発行、元 unit と観測用 C の O0/O2 ビルド・実行は終了値0。入力0・5・11で `13, 19, 8`。 | 条件評価・失敗経路1件 | 0件 |
| 02 通常加減算 | 全3モードで同じ層を通過。入力0・1で `0, 233`。 | 条件評価・失敗経路2件 | 0件 |
| 03 別値の負対照 | 全3モードで CHECK・C17 発行要求は終了値3、`INTEGER-DIVISOR-ZERO`。C17 成果物 stdout は0 bytes。 | C17 成果物、strict C17、native は未到達 | 同左 |

各正例で既定 check と明示 check の生成 C はバイト単位で一致しました。assume の生成 C では helper と元 entry の assertion 経路がなく、01 の通常除算を保護する生成コードは残りました。元 entry の各 native は stdout・stderr とも0 bytes。観測用 native の stdout は表の各値に LF を付けた実バイト列で、stderr は0 bytes でした。観測用 C は原 C17 を変更せず include した別の派生物です。03 は `denominator` の真の契約が、別値 `requested` の除算を受理させないことを確認しました。

真の補助正例と静的負対照のみを測定しました。補助 raw を個別 GET し、公開証拠21点と補助固定原本6点を投稿本文から復元して bytes・SHA-256 を照合しました。 [補助 raw・未実行範囲](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797634943)
