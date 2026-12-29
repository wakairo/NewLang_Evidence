# 第22回 Track F の事前固定

基点 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`、tree `f8bd437951551cc14740572808b235bf7a529897`。Pank Minus 0.7 の §§7.4、8.4、10.1、13.5a–c、17.4、18.1a–e、18.8、27.3、27.5–9 と errata。有限の対照の要求は oracle.json。仕様上の正例に対する既存実装の精度限界は測定で別記し、入口ごとに基線の受理を維持する。負例の期待は原則として目的で固定する。C17 が誤って受理した負例は実行しない。

- 事実を導くには実引数、実 owner、live scope、現在値の版、実際に到達する辺の対応が必要。要約、本体、又は両者の併用でも、前提が不足した試行の事実を次の試行に持ち込まない。effect が不明なら影響域を保守的に扱い、監査・再検査の理由に残す。要約監査の無比較は根拠として数えない。
- 短絡の右辺は必要な辺だけ一度評価する。飛ばした右辺も型と名前を検査する。0 でない singleton と 0 を含まない複数値、0 が到達する対照を比較する。
- 正常と失敗の出口で、その試行で得た元の責務を処理する。別 Domain、終わる貸出、書込みで失効した絞込みから証拠を作らない。#2611 の既知ループは初回 break と後続の非評価を実行で確かめ、注意の消失を別に追う。
- 比較対象に公開 G07・V07・B19・S30、前回の固定集合・途中版を含める。原本の構造を持つ V07 が CHECK／通常 C17／公開 oracle の実値まで届くこと。B19 は元の理由で拒否。基線が受理する入力の失う受理0、目的負例の誤受理0。先頭診断の到達・利用可能性を維持。前回の条件に従い重い行と集合では時間1.2倍、最大RSSは1.2倍と256 MB増の大きい方を物差しにし、異なる負荷・観測不能は区別する。

[準備 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8171575495) · [基点の仕様](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_Minus_0_7_Errata.md) · [前回の測定条件](https://github.com/wakairo/NewLang_Compiler/issues/2615) · [ループ](https://github.com/wakairo/NewLang_Compiler/issues/2611#issuecomment-8161018146)
