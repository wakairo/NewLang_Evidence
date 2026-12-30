# A・Bの通常コンパイルと、将来の本体なし要約

Pank Minus 0.7の現mainでは、既知非循環の直接呼出しを同じ意味的単位で検査する。下限を、呼出し先本文又は同じ根拠で実現できる。本体を物理的に取れない別プロセスの可否はこの版の完成条件と別。 [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8956-L8962) · [§28.8–9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8375-L8426)

| 公開ケース | 裁定と現在の観測 |
| --- | --- |
| A_choose | 既にある二つの適格な直和から一つを返し、実他方を各腕で終了する。HeapArrayは§26.26a、ptr対照の形は現§18.1eのlexical IF。公開Aは返却後の終了だけを要約で観測。両方とも長さ4のため、どちらの長さかを見分けた試験ではない。 |
| A2_param_known | **現行下限内。** §3.2cは積の複数の直接HeapArray fieldを許す。実Copy引数falseで既知の腕、同じ実bの長さ8。選択後の実ownerから新たにspanを得るのでindex6の条件が成立。ptrで選ぶ前の参照の生存を主張する§18.1eの除外は該当しない。助言では本体ありでも `SPAN-ELEMENT-BOUNDS`。 |
| B_grow | 取得失敗は未消費の入力ownerと内容・長さを返し、成功割当は新ownerと古いownerの終了を返す。この公開例はwant=0なら元ownerのままok=trueなので、単なるtrueからfreshを導けない。別領域にデータを写す機能はこの試料にない。実測は返却ownerを終了するまで要約のみ。 |
| B2_len | **現行下限内。** 旧len4とfresh len8の全到達辺でindex2<実len。公開試作では本体を使って通る。 |
| B4_len_if_ok | **現行下限内。** 新owner成功だけがok=trueで、同一Grownのwhole分解から得た同じokを検査する。そこに達する各辺で実dataのlen=8、index6<8。他の辺は読まない。§§13.5a,c、27.3–4、34.1/7/8の有限な対応と§§3.2c、25.6/9の長さを使う。公開試作は本体ありでも `SPAN-ELEMENT-BOUNDS`。 |
| B3_BAD_len | **規範拒否。** 旧len4のまま戻る合法な確保失敗で無条件のindex6が範囲外。成功時だけの観測で受理としない。 |

**将来の要約。** 実引数と別名の前提、選択に使った実Copy値及び結果tag/Copy field、実結果の来歴、元/新の長さ・要素・責務、間のcompleteな場所/種類/範囲の効果、各退出のpost-stateを一緒に表す。Aでは選んだactualの借り直し、選ばないactualの終了、旧借用の失効を区別する。Bでは失敗／不要の同一実元と保持事実、新規成功のfresh実元・長さと古い実元の終了を区別し、各実前提を代入してから結果の条件を使う。署名が示す退出後の責務だけでは、領域同一性や長さは導けない。差替えは同じ実入力とalias前提で新しい前提を満たし、callerが依存した効果と退出の保証が従うことを確認する。 [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L383-L431) · [§13.5c](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L2990-L3013) · [§25.9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L6334-L6362) · [§28.8–9](https://github.com/wakairo/NewLang_Compiler/blob/0a4864c91a5b9d7176f55df9ffaa9de554be9e1d/docs/reference/NewLang_v0_spec.md#L8401-L8426) · [助言の実測](https://github.com/wakairo/NewLang_Evidence/blob/75054a6e84854054a91eb7cb97f6f9033a369ffb/advisor-probes/compiler-0a4864c9/results/summaries.txt)

独立保存、別プロセスで実際に本体を遮断、caller継続、C17/link/native、差替えの8段階は別に記録する。ここでは規範裁定と公開実測の確認を行った。
