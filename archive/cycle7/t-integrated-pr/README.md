# 統合Draft #2471 の通常PR計測

固定HEAD `9a483d431f39f4a5675724f19b1f47f875be832e`、base `103c058dc362e74732f79d1f86017387973bcdb5`、実行時のmerge commit `d9e1b6629686e4d1af508633adcf233a0351d0b0`、tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。T が attempt 1 の両workflowと、同じmergeを使った全11実行jobの通常 `PR` 範囲を照合した。 [Tの記録](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)

必須8件・全16 jobが成功した。最後の必須job完了まで323秒、実行と集約を合わせたrunner時間1,729秒。`measurement.json` はjobごとの開始・終了・結果、`scope.json` はログから取り出した選択範囲と登録数。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51467738824/attempts/1) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/51467738927/attempts/1)
