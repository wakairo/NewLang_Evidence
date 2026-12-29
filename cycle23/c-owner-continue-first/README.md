# 第23回 C · 所有者入り積の組み直しcontinueの初回候補

#2630 HEAD `5eca7408beddb948214dd2619b5d8fd08700aa7b`、tree `f83570124fca32356dac983be313c82430c2b003`。baseは #2629 HEAD `56bbd418724dc7d40636aac87a86bb4fe2e93918`。

GCC 14 Release frontend-only。焦点CTestは7/7。初回はp733_driver_testを未組立で2件がNot Run、追加build後に同じ試験を実行した。p694で正例 `rebuild-owner-continue.nl` を使い、hostの1,406箇所の確保故障と出力のstage/commit障害で、名前付き出力の保全・一時出力の清掃・回復を確認。

組み直した積を返すBreakで通常のraw内容の合流を省いていたため採用保留。外側のplaceと実Domainの照合とは別に、rawの現在値を合流する処理を点検する。実行不一致は確認していない。先行PR #2629には本差分を含まない。 [保留の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8176810584)
