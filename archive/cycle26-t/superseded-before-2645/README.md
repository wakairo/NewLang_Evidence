# 第26回 #2645への集約前に走った3候補

#2642、#2643、#2644は同じ実main基点 `d6cb9442` の自然PR。完成条件と原本09・11を含む #2645 に採用候補を集約するため、旧候補の必須・早期run、実行済みjob、取得できた原ログを中止操作の前に固定した。 [#2642](https://github.com/wakairo/NewLang_Compiler/pull/2642) · [#2643](https://github.com/wakairo/NewLang_Compiler/pull/2643) · [#2644](https://github.com/wakairo/NewLang_Compiler/pull/2644) · [#2645](https://github.com/wakairo/NewLang_Compiler/pull/2645)

採録時点で3候補のProductionはいずれも3/3成功し、必須外早期は各2/2成功。validationは#2642が12成功・1実行中、#2643が9実行中、#2644が1成功・8実行中。失敗・時間切れのjobは観測されなかった。各runの終了結論はこの時点の個票に記録した。 [中止操作前の個票](before-cancel.json) · [取得済みの原ログ](before-cancel-log-excerpts.json)

#2644のProduction f1で、`p2468_affine_sums.integration` と `p2557_holding.integration` を実行し成功した。同じcheckoutとFull範囲のASan a3でも保持の実行成功を確認した。#2643のProduction f1では `p2468_affine_sums.integration` が実行成功した。 [実行行の原ログ](before-cancel-log-excerpts.json)
