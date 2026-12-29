# 第25回 M の事前判定（書式を再照合した版）

固定規範は Compiler `27111f448b86ae82852fa2e31ecaaccdcde38d2b` の Pank Minus 0.7、版の補正 E1〜E7 と公開済み追加。C の開始 SHA `50d290adcf5f10e3f7ff2edcc987322e85f63063` との相違は試験1ファイルで、仕様 blob は共通 `f0aef1cd96619c6018316813dfb664e0e3ec7f3d`。著者は M。2026年12月29日 12:56 UTC に、これら新規入力をコンパイラに渡す前の仕様判定を確定した。オーナーの既存公開研究と問題設定を知った上で、下のプログラムは固定仕様から新規に書き、これらについての実装出力、候補実装、要約結果を参照せずに判定した。書式を再照合した今回の版を実測に使う。初版と修正の根拠は [CORRECTIONS.md](CORRECTIONS.md) に保存した。実測担当はこの Git commit を参照し、結果を別の commit に追記する。 [オーナーの測定方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185993394) · [固定規範](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_Minus_0_7_Errata.md)

## 適合判定の根拠

- **配送引渡し `parcel_retry`。** 長さ3の確保後に下限2／4を使い、成功では callee が解放し、失敗では同じ値を `Retry` で返して caller が解放する。確保が失敗すれば新たな責務はない。正常結果の variant による責務は型から確認できる。
- **元の長さ `preserved_extent`。** 選ばれた `Some` の実 owner は、その枝で変更されていない元の長さ5の領域。 `false` の経路では解放してから `None`。長さを使う caller には型に加えて、正常 `Some` の実元の関係が必要。関係が示せない置換版ならこの証明の代わりに現在の長さを検査する。
- **別 field の交換 `sibling_exchange`。** 二段の直接呼出しで、実 `primary` の持ち主だけを入れ替えて旧値を解放する。実 `reserve` は別 field の3要素のまま。保持する span は交換と重ならない。3つの確保の失敗位置それぞれで既存責務を処理する。
- **一定の読取位置 `fixed_offset`。** 直接 helper の正常結果は2。比較の `2 < len(frame)` が証明するのは同じ添字2だけ。長さが不足すれば読まずに0を返す。
- **要素への更新 `change_element`。** `span<write,u8>` は0番目の書込みを許す。0要素なら操作しない。書込みから領域や要素数の変化を導かない。安全性の根拠は移転前から同じ3要素、実行時の期待は別要素（2番目）が0。
- **通常 ref の循環 `recursive_ref`。** 参照先の `u8` と Copy カウンタだけを仮引数に取り、0でなければ減算。caller が必要とする値の型・生存は、書き込まれた値を不明としても成立する。main の実入力4に対する `assert` は作者が真を保証する境界で、実際の結果9を照合できる。
- **§18.1c の六操作 `letter_case`。** 一度目の失敗は責務0件。成功後はordinary local の保管先に `Sealed` を置き、その際に得た `Vacant` を処理。次の確保が失敗すれば残った元の封を取り出して閉じる。二回とも成功すれば同じ variant の交換で古い封を一度だけ閉じ、その後で新しい封を取り出して閉じる。最後の `Vacant` も消費する。各成功世界で封の目印を比較する。独立 `close_letter` は `Sealed` arm の相対的な ptr／元の権限・live／範囲・競合 loan 条件を全 actual へ当てる。 `Vacant` arm にその責務は発生しない。二つの世界で異なる live root を合流結果へ出さない。
- **同じ二 owner と Copy 積 `two_scopes`。** 二つの空 Domain は具体的に獲得し、常に元の field へ戻す。反復カウンタを包む普通の Copy 積も別引数として更新。 `count < 2` の辺だけ加算し、二つの Domain は退出でそれぞれ一度終了する。有限回の計算結果は `assert` で観測する。
- **checked write を含む組み直し `refresh_gauge`。** 反復内の ordinary checked write は同じ live Gauge を保つ。 `ref_from_ptr` と write call の貸出を後退辺までに閉じる。次の反復を近似しても元の ptr/Allocation/Domain は追え、退出の解放に書込値の一般的な循環相関は不要。main の明示的な実入力で最後に13を確認する。
- **直和の whole carry `sealed_carry`。** 実 `Ready` の owner を一回移し、終了で exhaustive に消費する。 `Absent` 型検査と網羅性も残る。空 Domain の完了に書換えや別 owner の順序の証明は要らない。
- **対照。** `drop_vacant` は具体 variant が空でも non-Discardable の消費義務を欠く。 `heap_loop_slot` は source の選択外。両者は正例の分母の外で、コンパイラが拒否した正例の代替には使わない。

## 後続実測の記録

正例は固定の10本。要約の対照6本、§18.1c／ループ合成4本、全10本の内訳をそれぞれ示す。これらは目的を持って組んだ小標本であり、製品の適合率の推定ではない。 `ORACLE.tsv` の版と SHA、測定した compiler commit、binary、通常 CLI と本体非参照入口の argv、終了値と最初の診断を記録する。各正例について、次の四値を取る。

| 実測の値 | 条件 |
| --- | --- |
| `summary_only` | 通常 CHECK 成功。検査済み定義を供給し、全 callee 本体の再検査を閉じた入口で全定義が判定できた。 |
| `body_used` | 通常 CHECK 成功。本体を閉じると一つ以上の定義が完結せず、通常検査では本体を使える。実際の fallback／audit が得られた場合は併記する。 |
| `rejected` | 通常 CHECK が拒否。仕様 Oracle が accept の場合はそのまま正例分母に残す。診断の層を保つ。 |
| `excluded` | 道具・入口の制限で測定不能、又は最初から指定した対照。理由と入口を記録。正例の測定不能も元の10本から落とさず、測定不能数と測定可能部分の内訳を出す。 |

通常 CHECK と監査の `check` の両方を取る。定義提供側の最初の検査まで省いたという意味ではない。通常成功だけで `summary_only` と数えない。実際の separate compilation は §28.7 で Deferred。C17／native は通常 CHECK が合格し所有権条件を維持する正例に限って別に記録する。計測上の不足、実際のソースの誤り、規範裁定の変更が後から判明した場合は、元の oracle と測定を保存し、別の commit と説明を添える。 [§§28.7–9](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8343-L8422)
