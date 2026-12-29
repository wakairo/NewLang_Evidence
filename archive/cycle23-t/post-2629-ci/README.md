# #2629採用後のmainと#2630の固定CI

#2629は実main `7386181f97cbb252187685ee1fa3cb4c44f7aae8` に採用された。第一親は `ec0fd296e54facaf55a935917cab30123d6b3306`、第二親は `56bbd418724dc7d40636aac87a86bb4fe2e93918`。tree `f717033ed1e2bf746b0bc2a06ac400ab76ff886f` は、公開R40とS30を照合した#2629固定HEADのtreeと一致した。 [#2629の固定回帰](https://github.com/wakairo/NewLang_Evidence/tree/8fadd5a3293751293b25eb753046bcda8427d6f7/archive/cycle23-t/pr-2629) · [Gitオブジェクトと参照の照合](provenance-graph.json)

## #2629採用後の実main Full

06:39:40 UTCのpushで起動した必須2 workflowは、必須8/8・実ジョブ16/16がattempt 1で成功した。最終jobは07:13:43 UTCに完了し、経過は2,043秒、runner秒の和は16,283秒。scopeを決める11 workerのcheckoutはすべて実main `7386181f`、scopeは `Full`、prefixは空だった。GCCとASan a1はCLI入力一覧3,009件をそれぞれ照合した。 [必須名とjobの個票](ci-observation.json) · [checkoutと範囲の原ログ](job-log-excerpts.json)

| Workflow | 成功job | 作成から最終job完了 | runner秒の和 |
| --- | ---: | ---: | ---: |
| [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466158829) | 13/13 | 2,043秒 | 15,020 |
| [Compiler frontend/C17 reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52466158827) | 3/3 | 984秒 | 1,263 |

## #2630の台帳修正HEADと通常PR CI

固定HEADは `94e8be91308d6ed5e53081be3d53783b27ec96e5`、treeは `a8bbd7effde4d5082b8dd3b602319426a3ecf2b0`。合成merge `e138a93054c9aa16f7d7259abbfb5fd47761bef4` の第一親は実main、第二親はこのHEADで、treeは候補と一致する。範囲を決める11 workerの原ログはすべてこのcheckout、scope `PR`、prefix `p2557` を示した。GitHub Actionsのチェック名は `main` のrulesetに記録された8名を使い、固定runのjob ID・アプリID・HEADで対応付けた。 [#2630](https://github.com/wakairo/NewLang_Compiler/pull/2630) · [行別の実行記録](ci-observation.json) · [checkoutと範囲の原ログ](job-log-excerpts.json)

| Workflow | 区分 | 成功job | 作成から最終job完了 | runner秒の和 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159434) | 必須 | 13/13 | 938秒 | 3,470 |
| [Compiler frontend/C17 reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159413) | 必須 | 3/3 | 368秒 | 226 |
| [Compiler early coding GO](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159436) | 必須外 | 2/2 | 316秒 | 471 |

必須8/8・実ジョブ16/16がattempt 1で成功した。最終は07:09:40 UTC、必須の経過は938秒、runner秒の和は3,696秒。GCCは選択CTest 940件、CLI入力一覧はGCCとASan a1で各3,017件が成功した。ASan a4のログに `p2557_owner_continue.integration` の成功がある。早期の実checkoutも同じ合成mergeで、ASanとUBSanが各68件成功した。

必須外のTrack T試行は6/6成功。6 jobのcheckoutは `e138a930`、範囲は `PR`、prefixは `p2557`。最終は07:15:56 UTCで、経過1,314秒、runner秒の和3,033秒。15分条件を414秒超過し、最後のTrial ASanは747件成功だった。 [Track T試行](https://github.com/wakairo/NewLang_Compiler/actions/runs/52468159430)

旧stackedの入力一覧失敗、最初の再開の旧checkout、2回目の再開で同じmain親を確認した `0c37dfa9` の実行は、SHAとscopeを添えて別に保全した。 [再開と入力台帳の履歴](HISTORY.md)
