# 第7回の最初の通常PRの必須CI（Track T）

Draft PR #2470 の head `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`、base `103c058dc362e74732f79d1f86017387973bcdb5`、実 checkout `993087e7b73284cf3a0ec5742ffc8c0ecf837ec5`。判定に使った両 run は `pull_request` attempt 1。11の試験側 job のログで `PR` 範囲を照合し、必須8件と実 job 全16件が成功しました。 [PR](https://github.com/wakairo/NewLang_Compiler/pull/2470) · [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/51456233605) · [Compiler frontend/C17 reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/51456233601)

経過は作成 `22:44:41 UTC` から最後の必須完了 `22:51:25 UTC` までの404秒。runner合計は1,965秒。早期の2件と候補試行6件も成功し、必須側の集計は必須2 run のみです。GCC Debug は1,038件を実行し、旧見逃しに対応する5登録も正常版で成功しました。 [行別の計測](measurement.json) · [Tの確認](https://github.com/wakairo/NewLang_Compiler/issues/2453#issuecomment-8009135703)
