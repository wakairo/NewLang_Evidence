## P REPAIR ACTUAL · #2350 公開 source-fragment API

C CHANGES REQUIRED と公開 F FAST を個別 GET。旧 Draft HEAD `92379902186e6641581f20eed3da749b3645e77b` と旧自然 CI を保全。#2349 は両基点の FIRST と raw まで固定し production を未編集のまま保留しました。

公開 parser → CHECK を同一 source の `true`／`false` で比較し、AST kind・厳密な Bool package・API の失敗時の状態を実測します。通常の fragment の資格を既存の共通 Bool 処理と揃え、CLI の入口と未選択 fragment の境界を保って同じ Draft に返します。 [C CHANGES REQUIRED](https://github.com/wakairo/NewLang_Compiler/issues/2344#issuecomment-7866676691) · [F FAST](https://github.com/wakairo/NewLang_Compiler/issues/2345#issuecomment-7866668011)
