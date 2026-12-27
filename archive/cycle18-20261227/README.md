# 第18回の証拠の索引（2026-12-27 JST）

基点は main `d6ccd916123ea7df2e2e104601aafb55c2896d28`。採用は main `730126443b3adefc8c850441b50b9c38b2a742dc`（PR #2588、候補 `c7f100ce24625eb5746518c75d2de6bb3645d95b`。PR #2587 の中身を含む）。結論と残件は [締めの記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8123044293) 、mergeの前の記録は [ここ](https://github.com/wakairo/NewLang_Compiler/pull/2588#issuecomment-8123033526) 。

## 何を知る前に試料を固定したか

| 試料 | 固定した人と時点 | 結果 |
| --- | --- | --- |
| 独立原本（#2586）正しい40本、悪い40本 | R。22:17 JSTに `030f32a5` で固定。候補を渡したのは22:30。Cが締めの後に、SHA-256の一覧（ `a171d269…` ）と全部照合した | [原本と結果](https://github.com/wakairo/NewLang_Evidence/tree/8465a196cd44264298e57418f4b9f7125ac7482b) 。**公開済みなので、もう隠した試料としては使えない** |
| 普通に書いた16本と、誤りを入れた集合（#2585） | T。候補より先。公開しない半分は `cdcd0c48` で1回だけ | [cycle18-scale](https://github.com/wakairo/NewLang_Evidence/tree/f7153c933968cd08b4753aa3cdb00e3ed37473d0/archive/cycle18-scale) |
| 再帰の線と故障の例（#2557） | F。試作の中身を見る前 | [f2557](https://github.com/wakairo/NewLang_Evidence/tree/8008b884/f2557) 。次の回で使う |

R、Tの測定は `cdcd0c48`。候補 `c7f100ce` との `src` の違いは、未定義の動作の直し2か所だけ（Fが公開の20,389本で同じ結果を確認）。

## 所在（この索引を書いた時のcommit）

| Track | commit |
| --- | --- |
| P 統合、診断 | [e26tky](https://github.com/wakairo/NewLang_Evidence/tree/b9d8fc09f7ff42fc3580cba43b88c713db97e1b2) |
| P #2567 使い回し | [31rtar](https://github.com/wakairo/NewLang_Evidence/tree/0e3622b18d562628fb6fe1536839ad64573296e0) |
| P #2567 関数の要約（測定用） | [summary](https://github.com/wakairo/NewLang_Evidence/tree/8ac1ef6eee5ee5c3b0ba570f807cdb7afd4ae407/p2567/summary) |
| P #2557 再帰 | [p2557_recursion](https://github.com/wakairo/NewLang_Evidence/tree/582bf926aab9c60a3082c417098a871c9cf9595a/p2557_recursion) |
| B #2584 診断 | [5wjbzu](https://github.com/wakairo/NewLang_Evidence/tree/7216bbc1621fd0b96429cc303a6dd024c37ebc13) |
| F #2585 | [rtu8lt](https://github.com/wakairo/NewLang_Evidence/tree/e23ec06d1e18ab9ca56704182e00b10ea2fdbd4e/f2585) |
| V #2568 断られた82回 | [v2585](https://github.com/wakairo/NewLang_Evidence/tree/31fb5810d49e9f73a49311d9902fe4f5aea68334/v2585) |
| M 仕様の差分 | [cycle18_spec](https://github.com/wakairo/NewLang_Evidence/tree/ee7530afe0124c97e13e04f656db4d220fca84fe/cycle18_spec) |

## この索引に置いた物

- `oom/` ：検査の途中のメモリの確保を1か所ずつ失敗させる道具。断るべき77本（24,092回）と正しい40本（18,366回）で、誤受理0、異常終了0。版は `cdcd0c48` 。中のパスはCの作業環境の物。
- `remeasure/` ：前の回のRの原本を測り直した道具。
