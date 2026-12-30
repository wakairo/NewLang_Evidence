# #2270 第29回の到達観測

第29回固定main `4b8cfdd8`、GCC 14.2 Release frontend-only。既存Fの公開正・負7本を両入口で比較。陽性5本、消費済み使用と別backingの負例2本。14入口で通常の診断と生成物の内容は計装なしと一致した。成功側の生成物はコンパイラ指紋の先頭コメントだけを正規化した。

読取りを加えた `binding_use` はOneBackingの元placeとAllocation／raw backingを許可直前と直後に記録し、固定対照で許可判定に到達した。 `source_owner_choice` の両腕照合後・実腕再検査後の観測は0件。この固定対照が、別の許可経路を通って受理されたことを示す。第28回Fが観測した別腕・別履歴拒否と、合流後の許可に使った両入力の根拠は区別し、後者を保留。

第29回の有限の条件は [#2270](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8215837303)。追加観測で公開前認証の省略対照は増やしていない。再現は基線の別checkoutへ `python3 observe.py CHECKOUT` を適用して、基線と同じ設定でビルド後、 `python3 replay.py BASELINE_CLI OBSERVED_CLI`。配列アクセス用の別計装がなくても実行できる。
