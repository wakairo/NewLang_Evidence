# 第28回 #2648 Production先行記録

PR `a7dc21b74e6f49f0b452017469c533a5fdce7d38`、実main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、仮合成 `dfcb05142c04f5a111fe29138174342a20537084`（両親は実main、HEADの順）、tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2648)

Production初回自然PRは07:47:33 UTCに3/3成功、907秒・1,631 runner秒。f1とf2は原ログどおり実checkout `dfcb0514`、Full、prefix `[]`。CTestは各739/739、740/740。f1で `p2557_holding.integration`、f2で `p2011_composed_post_loan_readonly_result_use.integration` が実行成功した。集約の原ログで両receiptの分割digestが一致し、最新必須Production checkは同一job IDだった。 [Production run](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801039) · [原ログ抜粋](job-log-excerpts.json)

Compiler validationの観測時点は 2026-12-30T07:51:55.166570+00:00。runとjobのスナップショットを保存した。 [検証run](https://github.com/wakairo/NewLang_Compiler/actions/runs/52703801103) · [個票](ci-observation.json)
