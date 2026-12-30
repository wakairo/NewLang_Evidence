# 第26回 #2645への集約前に走った3候補

#2642、#2643、#2644は同じ実main基点 `d6cb9442` の自然PR。完成条件と原本09・11を含む #2645 に採用候補を集約するため、旧候補の必須・早期run、実行済みjob、取得できた原ログを中止操作の前に固定した。 [#2642](https://github.com/wakairo/NewLang_Compiler/pull/2642) · [#2643](https://github.com/wakairo/NewLang_Compiler/pull/2643) · [#2644](https://github.com/wakairo/NewLang_Compiler/pull/2644) · [#2645](https://github.com/wakairo/NewLang_Compiler/pull/2645)

採録時点で3候補のProductionはいずれも3/3成功し、必須外早期は各2/2成功。validationは#2642が12成功・1実行中、#2643が9実行中、#2644が1成功・8実行中。失敗・時間切れのjobは観測されなかった。各runの終了結論はこの時点の個票に記録した。 [中止操作前の個票](before-cancel.json) · [取得済みの原ログ](before-cancel-log-excerpts.json)

#2644のProduction f1で、`p2468_affine_sums.integration` と `p2557_holding.integration` を実行し成功した。同じcheckoutとFull範囲のASan a3でも保持の実行成功を確認した。#2643のProduction f1では `p2468_affine_sums.integration` が実行成功した。 [実行行の原ログ](before-cancel-log-excerpts.json)

## 取消後の実測

02:58:56–02:59:00 UTCに当該3本の未完了validationへ取消を要求し、GitHubの最終結論は3本とも `cancelled`。既に完了していた各Productionと早期の結論は成功。 [取消操作の個票](cancellation-actions.json)

| 旧候補 | validationの実job結論 | 必須2本で範囲を決めた11実行枠 | 実checkout | Fullのprefix |
| --- | --- | --- | --- | --- |
| #2642 | 12成功・GCC取消 | 10成功・1取消 | `2f9d67e8` | `[]` |
| #2643 | 1成功・8取消・集約4失敗 | 3成功・8取消 | `aba89686` | `[p2468]` |
| #2644 | 1成功・8取消・集約4失敗 | 3成功・8取消 | `89d7f4c1` | `[p2468,p2557]` |

#2643と#2644の集約8件は、各原ログで `cancelled or missing evidence` と終了コード1を記録した。#2642の取消GCCでは、`The operation was canceled` の直前にCTest 1,480件成功の行が出力された。#2643のClangは1,480件を完了し、当該 `p2468` も実行成功。#2644のASan a3は369件を完了し、保持を実行成功した。取消後に採録した47点の抜粋に、各候補の11実行枠のcheckout、Full、prefixと、完了済みの実行行を保全した。 [取消後の個票](after-cancel.json) · [取消後の原ログ](after-cancel-log-excerpts.json)
