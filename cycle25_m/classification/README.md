# 第25回 M、40定義の要約分類

第24回末の公開助言 `a3ea17b331827ed499922cec0347e6392d6b41a2` と P の公開個票 `21a5384f0f6f77146ab573cf5ac21be743325583` を照合した。助言側の Compiler は `27111f44`。P の個票は GCC 14.2 の別固定候補 `c8dc4106` を観測したもの。両者の記録で、この23入力の46件の定義名・先頭停止理由を一致確認した。この表は観測済み先頭停止の規範上の分類で、各案を入れた後の合否は未測定。 [助言の個票と集計](https://github.com/wakairo/NewLang_Evidence/blob/a3ea17b331827ed499922cec0347e6392d6b41a2/advisor-probes/compiler-27111f44/results/needs-body-by-definition.txt) · [Pの元集計と原個票](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement) · [オーナーの依頼](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185993394)

重複のキーは同じ unit の Git blob と定義名。 `L3_calculator.compile/parse_primary/parse_product/parse_sum` 4件と `G12.calculate_cell/enter` 2件はいずれも同じ blob 内の同じ定義の再記録だった。46→40。先頭の内訳は要約未適用22、前提8、usize加算6、その他の整数4。V07 と G07 は同じ系統の異なるソース版であり、40には両版の5定義を含める。系統上同じ5組を一つずつと数える場合は35。H09の4本は `go` の本文が同じでも unit と `route` の定義が異なるため4件。定義本体の断片が同じという理由で照合条件の異なる program をまとめない。 [重複の個票](duplicates.tsv) · [40定義の個票](classified-definitions.tsv)

## 5分類

各定義で先頭の不足へ対処する主な経路を一つ記録する。型・責務の基本契約と、同じ定義で追加で要る実値の証明は併存する。

| 主な経路 | 40定義中 | 該当と根拠 |
| --- | ---: | --- |
| A　言語として必ず扱うべき契約 | 19 | C01 `go_byte` 1、S24 `decode/encode/main` 3、S20 `linked_pair` 1、L3 の4、G07/V07 の10。順に、C 境界の実 `byte` と不透明 call、普通の `span<…,byte>` と明示長、checked ref の実固定 field、§34.8 A17 の型と局所 guard だけで成り立つ循環、定数 `largest_text()` と明示上限で守る局所演算。 `takes another owner or link`、`lends a link` は当該 C01／S24 の利用者の型名ではない。循環の正確な結果・停止・一般の別名は含まない。G07/V07 の実際の失敗箇所を一つずつ再実行して確認したものではない。 |
| B　合理的な費用で自動導出する契約 | 19 | `HeapArray` の値渡し16（13入力）の正常 variant と責務を選択された型・有限な本体から導出。さらに L06 `undo` の `saved` と `text`、G11 `step_robot` の親と実 `robots` 要素と他 field、G12 `calculate_cell` の `cells/steps/stack`。実引数へ fixed projection と途中効果を当てはめる候補。型だけで結果の元を決めず、必ず証明できる関係と情報の不足を分ける。 |
| C　作者の明示 | 1 | G12 `enter`。 `enter_formula` は必要時の `compact_steps` で `cells` の同じ要素にも変更しうる。本文を補う候補は、元の要素を blank にする順を保ち、その貸出しを閉じて、整理後に現在の field と添字で再取得すること。これが唯一の実装手段という判断ではない。精密な弱更新が扱えればソースを書き換えず直接判定できる。型だけで apart と仮定したり、`assert` で権限を発行したりしない。 |
| D　本体を参照できる場合の追加能力 | 1 | S27 `main`。 `build_and_sum` は二つの実 `OneBacking` を消費し、初期化、実リンクの観測・切断、両 EndRoot と全範囲の解放を行う。移転と成功 grant それぞれの義務は既選択。callee 内で起きる全段階を本体無しで自動導出して中継することは、今回の将来の要約下限には加えない。 |
| E　仕様上扱わないことが妥当なもの | 0 | 40の先頭停止に、この理由で除く具体例は確認できなかった。任意の循環結果、scope を越す貸出、未網羅効果からの純粋性、公表していない新しい権限発行などを新しい要約で保証する根拠はない。 |

G07/V07 の `reserve_saved/reserve_lines/reserve_text` は一度読んだ長さ又は個数と `extra` を `largest_text()` 以下にしてから加算する。 `count_matches/replace_all` も局所の guard の後で増分を作る。対象64ビットの範囲で使う定数結果と上界の経路が A の根拠。診断が数値だから作者が契約を書き足すべきだとは判断しない。一般の利用数や履歴容量へ広げる条件は別に記録する。 [G07](https://github.com/wakairo/NewLang_Evidence/blob/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d/good/G07.nl) · [V07](https://github.com/wakairo/NewLang_Evidence/blob/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d/changed/V07.nl) · [§§34.7–8](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8932-L8957)

## 将来の要約の下限と残る条件

C が第24回に選んだ方針を保つ。作者が公開する型や契約、定義から compiler が導出する実際の条件・効果・結果、利用側が使える証明力、追加解析の自由を分ける。§28.9 は同じプログラムの配布形態の意味を保つ。実装を差し替える場合に引き継げる証明を、同じ actual で満たす前提と必要な効果の不在・正常結果から照合する。 [第24回 C の選択](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8182443289) · [§§28.7–9](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8343-L8422)

| 下限の候補 | 残条件と不足時の扱い |
| --- | --- |
| 型、mode、値渡し、正常 variant の実責務。最初の実装対象は普通の直接関数に値で渡す `HeapArray` とそれを運ぶ既選択の値。入力 owner を一度移し、正常出口ごとに消費・保持・返す owner を対応付ける。 | 返った値の実領域や旧長さを守る保証には、実元と途中効果が別に要る。解放だけを証明できる caller を旧長さに頼る caller と区別する。異なる領域を返せる場合は現在の長さを検査する。調べた型・variant・effect と欠けた証拠を分けて返す。 [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L383-L438) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L7244-L7274) |
| actual・固定 projection・scope、その場所で起こりうる `Change/Reset/Exchange/EndRoot` と、場所×効果の種類の完備性。実際に重なる別経路の効果を合わせる。実元の terminal 条件は各 actual に対して証明する。 | 未網羅は不明。記載された効果は may。記載が無い場合に使える情報は網羅した対象だけ。新しい操作権限、失効した貸出し、純粋性、C 呼出しの省略・順序変更に結び付けない。親子の alias は、その時点の actual を代入してから確認する。 [§§13.5b–c](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L2919-L3107) · [§18.1a](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L4541-L4552) · [§31.2](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8694-L8709) |
| 全正常辺に成立する直接の定数、同じ値、局所の比較。循環については §34.8 の限定された型の範囲で、型・成立が必要な前提と保守的な効果を使う。 | 任意の戻り値関数、有界性の一般推論、停止証明は必須にしない。実値を局所 guard で確かめ、通常の失敗値を使う。真を保証できる値の前提には §8.4。権限、寿命、scope、解放は compiler の責務。 [§8.4](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L1507-L1536) · [§§34.7–9](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8932-L8962) |
| 仕様に沿って検査した provider の情報を caller に渡す時、検査済みの根拠が足りない場合を明示する。旧証明を再利用する時は、actual、効果、正常結果ごとの依存を保持する。 | 一般の source 公開契約、モジュール間の表現・形式、追加証拠の供給方法は Deferred。新しい構文を選ぶ場合は歴史照合と別裁定。分割コンパイルの試験や実装変更の再監査費用はここで観測していない。 [§§28.7–9](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8343-L8422) |

設計履歴は DI-011 の独立定義＋全 actual、DI-049／050 の普通の span／owner、DI-057 のC境界、DI-058／059 の variant 責務と Exchange、DI-061／062 の作者の値前提と循環の下限を KEEP。§18.1c の DI-013 は実元を持つ旧値の一回の取出しとして KEEP。廃止・拡張の errata 候補をここで選ぶ根拠は得られなかった。 [設計台帳](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/NewLang_Design_Intent_Ledger.md) · [設計判断手順](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/NewLang_Design_Decision_Procedure.md)

## 復元

固定P資料から `summary-probe-pair.jsonl.gz` と `historical-inputs.tsv` を保存し、`python3 reconcile.py /path/to/summary-probe-pair.jsonl.gz /path/to/historical-inputs.tsv` を実行する。照合は source blob と SHA-256、定義名、観測個数、先頭診断、重複表を使う。 `advisor-first-stop.txt` は公開助言の同一ファイル。実プログラムは個票の `archive/…:relative/path` を [固定履歴の参照](https://github.com/wakairo/NewLang_Evidence/blob/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement/historical-sources.tsv) の commit に当て、blob を照合する。M はこの表のために compiler を再ビルド・再実行していない。

新しい適合例の10本と対照2本は別の事前固定 oracle で判定済み。第24回の 398/421 は通常受理した既存入力の本体非参照試行。新規分の通常拒否を分母に残す。新規分の出力と分類は runner の別資料に属する。 [事前 oracle 再照合版](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
