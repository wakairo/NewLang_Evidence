# 第24回 #2631 の固定PR CI

修正版HEAD `766d7e1fa10af1ad7696799b21e4b7d1eb258518`、tree `033c0c30d60080b50f009dcec0c4e5c2cfafc237`、基線 `a7d6f11abb83f458a0806242932b3217d4a47478`。実ログの合成checkout `e97f49b374533438d5a64054ecf16dfdc12c33c7` は第一親が基線、第二親が修正版で、treeは修正版と一致した。 [#2631](https://github.com/wakairo/NewLang_Compiler/pull/2631) · [GitオブジェクトとCI個票](ci-observation.json)

## 修正版の実行結果

mainのrulesetにある必須8名を指定runのjob ID・GitHub App ID・head SHAで照合し、8/8・実ジョブ16/16がattempt 1で成功した。範囲を決めた11 workerは全て `e97f49b3` をcheckoutし、scope `PR`、prefix `integration`・`p2557`・`p2596` を出力した。 [必須contextの方法](https://github.com/wakairo/NewLang_Compiler/blob/766d7e1fa10af1ad7696799b21e4b7d1eb258518/docs/NewLang_Project_Development_Process.md#413-v0-compiler-first-の-git-native-証拠管理と安全性中心の-ci-c293--2026-11-08) · [原ログ抜粋](job-log-excerpts.json)

| Workflow | 区分 | 成功job | 作成から最終job完了 | runner秒の和 |
| --- | --- | ---: | ---: | ---: |
| [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52499360611) | 必須 | 13/13 | 803秒 | 4,270 |
| [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52499360620) | 必須 | 3/3 | 265秒 | 226 |
| [Compiler early coding GO](https://github.com/wakairo/NewLang_Compiler/actions/runs/52499360605) | 必須外 | 2/2 | 260秒 | 472 |

作成10:17:43 UTC、必須の最終job完了10:31:06 UTC。必須は13分23秒、4,496 runner秒。早期は同じcheckoutでASan・UBSanが各68件成功した。

GCCとASan a1で入力一覧の終了コード・先頭診断をそれぞれ3,017件照合した。GCCの実ログでは `p2596_s30_proof_route.integration` と `p2557_published_examples.integration` が成功し、sanitizerの対応分割にも実行行がある。S30の収録入力は公開原本とSHA-256が一致する。S30回帰の期待値は `rejoin` の狭い探索の拒否、広い探索の受理と10万未満の仕事量、strict C17 O0/O2で確保・解放各3件。 [S30の固定試験](https://github.com/wakairo/NewLang_Compiler/blob/766d7e1fa10af1ad7696799b21e4b7d1eb258518/tests/p2596/s30.py) · [公開規範例の固定試験](https://github.com/wakairo/NewLang_Compiler/blob/766d7e1fa10af1ad7696799b21e4b7d1eb258518/tests/p2557/published_examples.py)

## 初回の失敗と修正

初回HEAD `06161e2d914439e0815e26f96915b0d5562b0a36` のvalidationでは、GCC・ASan a2・UBSan u1がいずれも `cli.help` と `cli.no_arguments` の2件で失敗した。元ログのCLIは終了0で、`--trace-definition-proofs` の4行をstdoutに追加していた。修正版は `tests/integration/cli_test.py` の期待値に同じ4行を追加した。修正版の3構成の原ログで、同じ2登録の成功を確認した。 [初回validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52497846274) · [初回と修正版の照合](initial-failure.json)
