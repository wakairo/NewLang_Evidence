# 第22回 Track F 基点の追加観測

事前固定は `9c31bcafee3fcc2f929568bf05f8e302532aed1c`。準備の報告は [#2625](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8171774168)。基点 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の GCC 14.2.0 Release frontend-only。統合候補は準備記録の対象外。

- 既定、`NEWLANG_SUMMARY_ENTRIES=always`、`never` で、固定の正例8件と負例8件の判定、各構成22回の実行が一致した。既定構成の9つの監査対照を収録した。Domain formal のため要約の比較対象から外れる呼出しも記録した。
- G07 の両入口と GCC の生成 C 実行は成功し、公開 oracle の assert を通り、確保／解放は14／14。V07、B19、S30 の先頭診断は両入口でそれぞれ `P3-RESOURCE-LIMIT`、`FIELD-STALE-BASE`、`USIZE-ADDITION-PRECISION`。 [公開 oracle（G07・V07・B19）](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d)
- #2611 の export 対照では、旧 `b82b021c502affdd087c29d4013da60c9f4c2db6` の両入口に `UNENTERED-ARM` が出て、現行には出なかった。両版は CHECK とライブラリ生成を受理。現行生成 C の引数0・5で戻り値1を確認した。 [C の追跡](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8171285951)
- F の引継ぎ資料の公開集合20,389本。アーカイブの Git blob は `3434348d2209c16c2e79aea5c37eaa417f550f7d`。`--check` は受理5,214、拒否15,175。通常の C17 標準出力は成功4,860、exit 3 が15,513、exit 4 が16。この集計は各入口の基線値。前回 T の41,357本の集合や非公開の編集途中版は別に扱う。 [公開集合の取得手順](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-rtu8lt/handover/f)
- **資源の物差しの訂正。** 事前固定 README の「256 MB増」を、前回の比較器の式 `max(1.2 × 基線 RSS, 256 MiB)` に訂正する。同じ負荷で時間の重い行と集合を比較し、閾値近傍は同一環境の逐次測定で再確認する。今回の生の準備時間は構成別ビルドと一部並行して採った。 [前回の比較器](https://github.com/wakairo/NewLang_Evidence/blob/24a87959ac4355b6073a52bab576bcbc0f825cb7/archive/cycle21-sets/five.py)
