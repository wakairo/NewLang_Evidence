# 第30回 Track Mの適合裁定

実main e165edcdaee105632f821ff88d74baec78dddc5b、tree 4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c の Pank Minus 0.7、正本文blob 272bd6917caa484ad6313731e410f0375fecb49f。第29回と同じ正本文で確認した。以下は既存の意味論と解析下限から決まり、追加の言語規則を要しない。台帳の観測はP/Cが実際の採用候補で更新する。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326) · [現行仕様](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/e165edcdaee105632f821ff88d74baec78dddc5b/docs/reference/NewLang_Minus_0_7_Errata.md)

## 残っている公開6本

| 公開例 | 下限内の必須動作 | 負対照 |
| --- | --- | --- |
| h07 | 二つのCopy失敗理由と、成功時の同じ実payloadの一回の移転を区別する。 | 成功時のpayloadを保持も終了もせずに消す分岐。 |
| m3 | 同じ具体直和への詰め直しで、実payloadの元と責務を維持する。 | 構築へ移したpayloadを再使用する。 |
| m4 | 別の具体直和でも、詰め替えは同じ実payloadの移転として扱う。 | 由来の異なる実成分を交換して、一つの適格なownerであるとして使う。 |
| h09 | lexical IFより前にAvailableだった二つのwhole値から、未変更の片方を選び通常tailで返す。返さない側は各腕で終了する。§18.1eの限定の範囲。 | 返却しない実元の漏れ、または閉じた値を返す退出。 |
| A2 | 評価済みCopy選択値と、選んだHeapArrayの同じ実元・現在の長さの対応を合流後も保つ。長い側を確認して、新しく借りたspanの該当位置を読む。 | 短い側が選ばれる同じ合法な経路で長い側だけの添字を使う。 |
| B4 | 同じwhole結果の成功boolとdataを対応させ、成功した確保が返す長い現在の値で添字を証明する。合法な失敗時は元の短い値を維持し、長い側専用の添字を使わない。 | 同一の実失敗結果の短いdataへ長い側専用の添字を使う。 |

h07/m3/m4の根拠は §§26.1、26.3、26.12、26.24–26、34.4、34.8。h09は §§18.1e、26.1、27.3–4、34.2。A2/B4は §§3.2c、13.5a、13.5c、25.9、27.3–4、34.1、34.7–8/E8。汎用の異起源MATCH値合流、一般owner循環、伸長専用APIは今回の裁定範囲外。B4の「伸長」は新しい領域を確保して旧ownerを終了する既存語彙で表した処理。 [第29回の裁定と基線の記録](../cycle29_m/VERDICT.md) · [共通事実の設計](CONDITIONAL-FACTS.md)

## 追加の通常形と入口不一致

| 公開例 | 裁定・実装条件 | 基線の先頭診断 |
| --- | --- | --- |
| o3／a07 | 所有者一つを普通の直接呼出しへ渡し、実ownerを一回終了してCopy値を返す。tailの構文を適格性に用いない。§§26.1、27.1–3、34.8/E8。 | CUSTODY-TERMINAL-MATCH |
| o1／o4 | 同じ処理を実ローカルownerや別のordinary formalと組み合わせても、それぞれの実責務を別々に検査する。§§26.1、34.3–4、34.8。 | 単一formalのo1はCUSTODY-TERMINAL-MATCH。複数用o4は正対照。 |
| a05／a06 | Reportは空とu8のため静的にCopyかつDiscardable。二つ／一つの実ownerが終了した後に、正しい具体Copy直和を普通の値として返す。§§26.1、26.3–4、34.4、34.8。 | P8-SIGNATURE-PRECISION |
| a10 | aを終了してbを未変更wholeのまま返す。結果の来歴は第二実引数の値、責務はそのままcallerへ移る。§§26.1、27.1、34.2、34.5、34.8。 | P8-SIGNATURE-PRECISION |
| i1／i2／i5 | 一つのactive loop内の有限な消費MATCHの入れ子。対象loopのbreak、対象loopへのcontinue、関数へのReturnの各経路を分ける。内外の実p/qは当該経路で全て終了、後退値はCopy counter。§§26.9、26.24–26、27.5–9、34.4、34.8–9。 | CHECK 0、C17 4 V1-BACKEND-UNSUPPORTED。 |

i1/i2/i5のC17には別の近似で受理を決めず、全ての退出で実責務を検査し同じ宛先へloweringする。入れ子のMATCH自体はnested loopのDeferredに該当しない。C17生成の成功に加え、厳格C17とnativeで対象退出・値・matching releaseを照合する。負例は inner break／continue／Return それぞれで該当する実ownerを漏らす、終了後に再使用する、実引数二重渡しなど。先頭診断が無関係な型エラーの負例を合格にしない。o1/o3の修復も、呼出しの数・引数の数を減らすだけの特例で済ませず、消費／返却／終了の実対応を守る。 [公開原本の固定位置](https://github.com/wakairo/NewLang_Evidence/tree/53031c9993a4e2c066d68d4d1a3f7508026743b1/advisor-probes/compiler-e165edcd)

HeapArrayの対になる本文では、§§3.2c、26.26aが選ぶordinary引数・結果・具体直和のwhole移転に限り、同じ規則で照合する。HeapArray入りのwhole write replaceや借りた結果に範囲を広げない。閉じた5系統の両実装形を独立条件に含め、長さの2系統だけをHeapArrayに限定する。 [Rに渡す規範・規模](R-CONDITIONS.md)
