# 第31回 Track M　公開対照の規範裁定

対象は保護main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、正本 blob `272bd6917caa484ad6313731e410f0375fecb49f`。助言側の固定104本文のうち、owner対照40組80本文と長さ24本文を現行仕様で行別に判定した。終了値は固定助言報告の転記。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241379955) · [公開計測](https://github.com/wakairo/NewLang_Evidence/blob/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f/results.txt) · [全裁定](PUBLIC.tsv) · [現行正本](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md)

## ownerの規則

**一つの到達辺に、実際に移転・終了した責務と、その辺が返す実結果を保つ。** 各実成功の root/incarnation・Domain・Allocation・backing と、直和の現在tag/payloadを保持する。確保失敗は新責務を発行しない。各辺で誰がwhole値を受取り、他方をどこで終了したかを照合する。新しいlet/仮引数/結果placeは実ownerの元を変えない。正常合流では各実結果・外側availability・post-stateを同じ辺に対応づける。Return/break/continueは該当する退出にだけ流れ、正常合流に加えない。通常の直接callで実actual/formal/effect/resultを当てはめ、後続のscope/貸出もその実元に確認する。型や構文位置から権限を作らず、別辺の終了・来歴を混ぜない。 [§13.5a](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L2403-L2447) · [§13.5c](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L2990-L3013) · [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§§26.24–26a](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7222-L7274) · [§§27.3–4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7495-L7645) · [§34.2](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8858-L8864)

- **下限内。** n1/n2/v9のCHECK 0／名前付きC17 3は選択済みの入口差。n4のhelper、n5の未使用独立定義を別観測にする。c08/v1/n3/c02/v4/v5は同じ規則。入れ子は各通常tailを調べ、`&&`は選ばれた辺にだけ適用する。d05/v8は実payloadを保つか現在元を終える。e01は単一loop、失敗でCopyのみ後退、成功でこの回の現在ownerを関数へReturn、正常breakは空。e03のptrは同じ実packageをwhole carryする。 [§27.5](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7806-L7862) · [§§27.8–9](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7995-L8069) · [§34.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8880-L8885) · [§§34.8–9](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8956-L8968)
- **Deferred。** c03のptrは異なるlive候補を明示Returnで選ぶ。c07のptrは異なる元を一般MATCH結果で選ぶ。d06/d07は両側で、non-Copy `Claim` をもう一つの積のfieldに置く。HeapArray側のコンパイラ受理は未選択位置の観測。直接の複数HeapArray fieldの許可は既存。e03のHeapArray owner直和loop parameterは明文保留。 [§16.3.7／16.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L3904-L3933) · [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7244-L7274)
- **規範拒否。** 実ownerの漏れ、二重処理、消費後使用、正常辺の外側availability不一致。y05は未選択の型位置と二重移転を同時に含む。ptrの先頭型診断は後者への到達証拠にしない。新規「y05」を歴史上の旧5負例の一行と同定していない。 [§26.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6725-L6742) · [§26.26](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7238-L7242) · [§27.3](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7495-L7526)

## 集計

| 公開集合 | ptr版内の両入口受理 | HeapArray版内の両入口受理 | 両側が版内の対応組 |
| --- | --- | --- | --- |
| 新規19正例候補 | 10/15 | 16/16 | ptr 10/14、HeapArray 14/14 |
| n/v切り分けを足した33正例候補 | 16/29 | 30/30 | ptr 16/28、HeapArray 28/28 |

新規19本の助言raw観測はHeapArray受理18（うち版外d06/d07）、そのうちptr 10。ownerの正例候補以外は各側7本で、うちy05は型位置・目的負例が重なる。104本文に裁定保留は無い。合成例の健全性・定められていない内部計算量や一般の深さ上限はこの有限裁定から結論しない。

長さ対照はMinus 0.7の下限の正例15本、範囲違反の規範負例5本、Deferred 1本（g11、Copy直和の積field）、採用済みの追加A12の正例3本（k01–03）。g16は既存の現spanのlenを確認する対照。g06は現在の二つの到達長がどちらも十分、w03は第二成功new len2が実際に可能。先行表のk01–03の「構文外」は、E2で測る旧版の分母に限る。現§5.2は乗算を加算より先に結びつけ、固定試料の受理はA12の意図に合う。k01／k02の添字は最大15、k03は同じ上限を得て実span長も確認する。現行で受理された追加3本はMinus 0.7完成の分母へ加えない。 [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L383-L415) · [現§5.2](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L1245) · [§25.9](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6334-L6362) · [E2](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_Minus_0_7_Errata.md#L14) · [A12と版の分母](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_Minus_0_7_Errata.md#L43-L52)

この集合は開発用の公開対照。次の独立試験に渡す資料は [形態軸と件数](R-AXES.md)。

## 第29回の隔離7系統の追記

#2652の固定観測は6/7。残るHeapArray系統は「Copy条件が直接選んだfieldを通した長さ」で、通常CHECKと名前付きC17はともに `SPAN-ELEMENT-BOUNDS`。事前に固定した7系統の分母と、当該系統の未観測の実行経路はそのまま記録する。今回受領したのはこの抽象条件と診断であり、独立入力の構造や失われた具体事実は判定していない。 [第29回の事前条件](../cycle29_m/R-CONDITIONS.md) · [固定候補の記録](https://github.com/wakairo/NewLang_Compiler/pull/2652)

| 公開対照 | どの事実が長さを支えるか |
| --- | --- |
| A2 | 既知の実Copy引数により、元からある適格な直接fieldの一方のownerを選ぶ。選んだ現在ownerを新たに借り、長い側だけで成立する添字を読む。 |
| B4 | 確保成否で返るownerが違う。同じwhole結果から得たCopyの成功flagで、実新ownerの長さが得られる出口を絞る。 |
| 第31回のg系 | g04は同じflagを別のCopy束縛へ渡す。g07はwhole分解の前に、同じ実結果のCopy fieldを読む。g08は既知非循環relay、g06は再取得後の全到達長が十分という比較。g16は現spanのlenを直接確かめる。これらの通過は旧隔離試験の当該一行の合格観測に代えない。 |

**規範境界。** 適格な固定fieldからの全体移転又は字句貸出しで、同じ評価済みCopy条件、実field／実ownerと長さ、今回のspanを同じ到達辺に結び付ける。この有限関係だけで対象添字がすべての到達辺で範囲内なら、同じ意味的単位の通常コンパイルにおける下限に入る。§34.8/E8は既知非循環の直接呼出しに本体又は同等の根拠を許す。判断に必要なfield型、actualの対応、現ownerと失効の有無が抽象報告から得られない部分は個別原本の未判定として残す。型や別の結果のCopy値だけで現在の長さを得たり、選択されていないfield位置や古い貸出しを使ったりする形は、この下限から正例と導けない。 `SPAN-ELEMENT-BOUNDS` は両入口で境界が証明できなかった観測であり、単独では拒否の妥当性を示さない。 [公開A2/B4の裁定](https://github.com/wakairo/NewLang_Evidence/blob/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m/SUMMARY-FLOOR.md) · [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L383-L415) · [§13.5c](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L2990-L3013) · [§25.9](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6334-L6362) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8956-L8962)
