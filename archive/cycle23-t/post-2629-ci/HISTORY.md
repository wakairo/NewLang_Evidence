# #2630 の再開と入力台帳修正の履歴

## 旧stacked baseの検査

HEAD `0c37dfa921fb46b129a5527a30c63719168f0b2b` のstacked baseは `56bbd418724dc7d40636aac87a86bb4fe2e93918`。合成merge `c807363052b7fe9192958162994910badb0d0c46` はこのbaseを第一親とし、treeは `e195562450c03191ed10649228ffbf0c73ebf5d6`。validation `52465752870` のGCC `162305219846` とASan a1 `162305219844` は、このcheckoutのPR範囲で入力一覧の照合に失敗した。両ログは `review .nl inventory change` に同じ8パスを記録した。 [旧失敗の原ログ抜粋](stacked-inventory-log-excerpts.json) · [旧validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52465752870)

## mainへの付け替え直後の再開

06:41:11 UTCに閉じ、06:41:18 UTCに再開した。発行されたrunのAPIが表示したPR baseは実main `7386181f97cbb252187685ee1fa3cb4c44f7aae8`。原ログで確認したcheckoutは、Productionの両分割、validationの9 worker、早期の両jobとも旧合成 `c8073630` だった。Productionとvalidationの範囲はFull。Productionは両分割で738件ずつ、集約まで成功した。validationは9 workerの取消後に4集約が失敗し、runはcancelled。早期の2件はそれぞれ68件成功した。 [初回再開のProduction](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466397139) · [初回再開のvalidation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466397087) · [初回再開の早期](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466397097)

## 同じHEADでの再開と台帳修正

06:47:48 UTCにGitが返した合成ref `4206129436da891e3546a9c556c61163a09dc1ea` の第一親は実main、第二親は `0c37dfa9`。06:50:24 UTCの再開後、同じ両親・treeを持つ `cca635eb50e672988dfd8229d64b4aa0e97c9f2e` が公開refになった。再開2回目のProductionと、原ログを取得したvalidationのworkerは `42061294` をcheckoutし、範囲はPR、prefixは `p2557`。Productionと早期は成功し、validationは台帳修正HEADの発行後に中止された。 [再開2回目のProduction](https://github.com/wakairo/NewLang_Compiler/actions/runs/52467660305) · [再開2回目のvalidation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52467660246)

台帳修正 `94e8be91308d6ed5e53081be3d53783b27ec96e5` は `ci/minimum/corpus.tsv` の8行追加で、旧stackedの2失敗が列挙した8パスと完全一致した。修正後の合成merge `e138a93054c9aa16f7d7259abbfb5fd47761bef4` は実mainと修正HEADを親とし、treeは修正HEADと同じ `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。 [Gitオブジェクトと再開時刻](provenance-graph.json) · [旧失敗と追加行の照合](inventory-fix-proof.json) · [実行・checkout・scopeの原ログ抜粋](job-log-excerpts.json)
