# 第26回 Track F 直和の実variantと包み返し

**判定は採用可。** 固定head `700879a5cc5bc7e29bf934cb0bfacddb21752272`、tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e`。比較元は直前の `514662c1daf5ce309918a26ef9721a30b50a9631`、tree `283e168dc0f28d1de2c2c3af06086ea1327aab18`。e2の先行裁定後の差分を対象とした。

- **仕様とコード。** 固定の `CURRENT_SPEC` が指す Pank Minus 0.7 本文の §§14.5–6、18.1a–d、26.12–13、27.9 と errata を照合。§26.26a の HeapArray を運ぶ直和は追加 A9 であり、今回の実 ptr／元Allocation／元Domainの対応は §18.1a の規則で判断した。定義はvariantごとにpayloadの型からfieldの位置を得る。実呼出しでは実variantが検査済み集合にあること、元rootの現incarnation・Domain・backingの関係、終了時の元root・Allocation・Domainの状態を確認する。Copyと空の腕はownerの終了を要求しない。C17は実引数のtagで分岐するコードを生成した。 [実呼出しの入口](https://github.com/wakairo/NewLang_Compiler/blob/700879a5cc5bc7e29bf934cb0bfacddb21752272/src/semantic_check.c#L1633) · [終了の照合](https://github.com/wakairo/NewLang_Compiler/blob/700879a5cc5bc7e29bf934cb0bfacddb21752272/src/semantic_check.c#L1695) · [C17](https://github.com/wakairo/NewLang_Compiler/blob/700879a5cc5bc7e29bf934cb0bfacddb21752272/src/c17_copy_call_internal.h#L2209)
- **正例。** 二つの実ownerを異なる配置・大きさで同時に保持し、既知directの明示Returnとtailからそれぞれ包み返した。空／Copy積／ownerの戻り値は3／97／83／41。通常 `A1:1 A2:2 F2 F1`、最初の確保失敗 `N1:1`、2回目の失敗 `A1:1 N2:2 F1`。タグ宣言順の変更でも再現し、公開01／03と既存のHoldingも成功。
- **負例。** 二つの実ownerの一方の役割だけを交換するとAllocationは `P193-CALL-BACKING`、Domainは `P193-CALL-DOMAIN`。sum／ownerの再利用は `P3-USE-AFTER-CONSUME`、非実行腕のpayload破棄は `P6-PAYLOAD-DISCARD`、確保失敗側とowner腕の終了漏れは `P5-SCOPE-OBLIGATION`。すべての拒否で出力保全を確認。
- **公表済みの未成立境界。** 公開09／10は候補 `ALLOCATED-ORIGIN-JOIN-PRECISION`、11／13は候補 `P193-CALL-ROOT`。前者は確保結果の出所選択、後者は一般の拒否時返却の試料。公開16の成功は各腕が同じ既知終端を呼ぶ範囲。合流済みの異なる出所を一般に保持する保証には含めない。

GCC 14.2.0、CMake 3.31.10、Release frontend-only。21本のCHECK／名前付きC17が基線3受理・18拒否、候補7受理・14拒否。厳格C17のO0／O2で基線16/16、候補40/40、候補ASan＋UBSan 40/40。Holding恒久試験は両版で成功。Clang・LLVMバックエンド・全CTestは未実測。
