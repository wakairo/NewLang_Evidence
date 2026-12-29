# Cへの掲載原文案

## #2596

Track: Coordination

第25回の M 照合で、第24回末の公開個票46件を同じ unit blob・定義名で照合しました。L3の4件とG12の2件が再記録で、実数は40定義。V07/G07の5組は版ごとに計10件をこの分母に残しました。先頭の停止は要約未適用22、前提8、usize加算6、その他整数4。 [助言側の個票](https://github.com/wakairo/NewLang_Evidence/blob/a3ea17b331827ed499922cec0347e6392d6b41a2/advisor-probes/compiler-27111f44/results/needs-body-by-definition.txt) · [照合した個票](https://github.com/wakairo/NewLang_Evidence/blob/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification/classified-definitions.tsv)

| 主な対処 | 定義数 | 内容 |
| --- | ---: | --- |
| 言語として必須 | 19 | Cの `byte` 境界、byte span と固定 field、型と局所条件で判定できる循環、既に明示した上界。 |
| compiler が導出 | 19 | HeapArray 値渡し16（13入力）と、現に分かる固定 field・実引数の効果3。 |
| 作者が明示する候補 | 1 | G12.enter の、同じ領域に触れうる処理をまたぐ貸出しを終えて取り直す形。 |
| 本体のある場合の追加能力 | 1 | S27 の実 grant 二つを初期化・使用・終了・解放まで一つの本体で合成。 |
| 仕様上対象外 | 0 | 今の40件の先頭をこの理由で外す具体例はありません。 |

入力の移転と正常 variant の受取責務を型と本体から照合し、実結果が元の領域だと分かる条件は別に記録する方針です。完備性は場所×効果の種類ごとに持ち、実引数の別名へ代入します。C の作用や未網羅の効果は当該情報を使って推定しません。通常拒否・本体使用・要約のみ・除外を別値にした新規測定では、固定の正例10本を使います。旧 oracle は保持し、書式誤りを出力なしで訂正した固定版へ切り替えました。 [判定の根拠と残条件](https://github.com/wakairo/NewLang_Evidence/blob/f433519809f2aeaf5e3044ab77cc46a537c64c4e/cycle25_m/classification/README.md) · [新規事前 oracle](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)

## #2557

Track: Coordination

M の第25回の仕様照合では、§18.1a・§18.1c・E4 に沿って、各 actual の ptr／Allocation／Domain の対応を必要とするのは旧値の terminal です。独立定義の `Sealed` の腕に有限の相対的な条件と効果を持ち、`Vacant` に実 payload の条件を割り当てません。置換 helper は具体的な whole write loan、一回の置換と実旧値の返却を照合します。Empty→Held、Held→Held、第二確保失敗、最後の旧値までを同じ六操作の例で事前判定しました。 [固定対照](https://github.com/wakairo/NewLang_Evidence/blob/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2/probes/letter_case.pank) · [§§18.1a–c](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L4541-L4576)

一つの active loop で同じ実 owner を field ごとに戻す場合、Copy の値を別引数又は field に置くこと、owner が複数あること、確定済みの非HeapArray 直和を運ぶことは下限内です。同じ live root に毎回 checked write を行い、貸出しを反復内で閉じ、循環する書込値の精密な関係を使わずに終われる例も含めます。入れ子、HeapArray の loop parameter、任意の循環相関は別の公開判断です。固定ソースの実測結果は oracle と区別して掲載します。 [規範判定](https://github.com/wakairo/NewLang_Evidence/blob/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2/README.md) · [§34.9](https://github.com/wakairo/NewLang_Compiler/blob/27111f448b86ae82852fa2e31ecaaccdcde38d2b/docs/reference/NewLang_v0_spec.md#L8958-L8962)
