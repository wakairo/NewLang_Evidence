# 第16回の証拠の索引（2026-12-27 JST）

基点は main `56c8f060`。採用は1本：main `a5341244dd5b7aba2e567075c9456ee6dab2c566`（PR #2562、候補 `39cb9c736fc4d2753519e394947f741c7d7e1f47`。#2563、#2564、#2565 を含む）。結論と残件は [締めの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8101259162) 、mergeの前の記録は [PR #2562](https://github.com/wakairo/NewLang_Compiler/pull/2562#issuecomment-8101234523) 。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本（#2561）正しい87本、悪い30本 | R。2026-12-26T15:12:21Z、commit `411b5385fe4f5e35cd503a22236c3dc8e4d48fd5`、候補のcommitより前。Cが、branchの履歴とSHA-256の一覧で照合した | [原本と結果](https://github.com/wakairo/NewLang_Evidence/tree/1681e55cc64abe82b86e6ea246ebab6f98e062e8/cycle16-r) 。**公開済みなので、もう隠した試料としては使えない** |
| 集合（#2558） | T。候補より先。腕と割り算の乱数は、Fの指摘の後に足した | [集合](https://github.com/wakairo/NewLang_Evidence/tree/56c380dc44084afffac6d25552a44264e1027168/archive/cycle16-sets) |
| 審査の線（#2558） | F。候補より先 | [線](https://github.com/wakairo/NewLang_Compiler/issues/2558#issuecomment-8095964505) |
| 移行の比較の線（#2559） | V。後ろの8件を開く前。ただし、速さを「中央の値で読む」は測った後 | [線](https://github.com/wakairo/NewLang_Compiler/issues/2559#issuecomment-8095978520) |

## 所在（この索引を書いた時のcommit）

| Track | commit |
| --- | --- |
| P #2555、統合した版 | [p2555](https://github.com/wakairo/NewLang_Evidence/tree/806d9d31860ebe0ec4fa4a584f1c432f00ae3e81/p2555) |
| P #2554、#2557（まだmainに無い直し） | [p2557](https://github.com/wakairo/NewLang_Evidence/tree/89b87317220ebc349cae01ff32b7e2848bea9899/p2557) |
| P #2476 旧い経路 | [p2476_cycle16](https://github.com/wakairo/NewLang_Evidence/tree/d84e28f5e9a2bb9c46734691097506561ff9c617/p2476_cycle16) |
| F #2558 | [branch](https://github.com/wakairo/NewLang_Evidence/tree/f4faf2273510d4a5fb833ef905e059d01bb5f12a/f2558) |
| T #2558 結果 | [track-t-memo](https://github.com/wakairo/NewLang_Evidence/tree/00a67614625100711528993060b837ce625336f8/archive) |
| M #2560 | [m2560](https://github.com/wakairo/NewLang_Evidence/tree/6a28c75b78cc6aa481f91bdbcae5b4036e0e2ce2/m2560) |
| V #2559 | [v2559](https://github.com/wakairo/NewLang_Evidence/tree/2562c531f07504ece9084d108e2bed922c20b1b9/v2559) |
| B #2559 整えたC、後ろの8件 | [b2559_c1_changes](https://github.com/wakairo/NewLang_Evidence/tree/68f94c41ba5f760b064a7fb563004bf0139b91e9/b2559_c1_changes) |
| 完全移行 #2559 | [full-move/pico](https://github.com/wakairo/NewLang_Evidence/tree/b9b4126728ced94f623c2ba02e0d7807a6bf0c73/full-move/pico) |
