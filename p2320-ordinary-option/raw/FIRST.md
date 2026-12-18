## P 編集前 FIRST · #2320

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2320#issuecomment-7830906691) の無変更 main `8e47a55bd2d4e5b4cd5a45f67a2b19e3a112f1f7`、tree `8451779a784fa8903e684b48ec70a606c7ae732c`。別の P 作業ツリーで GCC Release frontend-only を構築し、`newlangc` SHA-256 `4c7c47835c2ed150cf75f8cca38edd616d4c73cd947e93c169efeae2b4dcabdf`。独自対照の凍結リスト `a58420b7e57b48358ee3ccd147512f273642591cfd231c8b5b865102e262db37`、oracle `feaf89536cc55a2e98da95555c0822157e5ca6b7de6e5b7607cd0c3d3d9f93d9`、基点結果 JSON `9c177b828281819cb603e5171807372ec09927f3a359d52308a72908ddf014f6` はいずれも SHA-256 です。

**正例と最初の到達差。** `u8-transport` は実 Bool の両正常辺で Some(37)／None を得て、ordinary helper の値引数と結果、型付きの通常束縛（初期式から型を決定）・Copy、実 variant の value match を通る想定です。観測値 37／91（None の代替）／37（Copy 元）。`usize-transport` は実値 613／1003／613、arm 順を反転。両方とも Some の payload 評価は全呼出し中1回、観測する3回の match の選択 arm は Some、None、Some。§26.3 の `Option<u32>::None`／`::Some(u32(42))` を参照し、今回の `usize` と通常 unit entry・assert の追加 harness を区別した `spec-construct` の実値は 7／42。無変更 CHECK では最初の concrete Option 型で止まり、u8 は `ARRAY4-FORM-UNSUPPORTED`、usize は `REC-TYPE-PROFILE`。通常 C17 CLI も同じ入口で exit 3、stdout 0、既存 named output 保全。owned／strict native は未到達です。

**負例。** variant の unknown／別型由来を `P6-UNKNOWN-VARIANT`、None の payload・Some の省略を `P6-CONSTRUCTOR-SHAPE`、型違いの payload を `P6-PAYLOAD-TYPE`、欠落／重複 arm を `P6-EXHAUSTIVENESS`、None の束縛を `P6-PATTERN-SHAPE`、異なる Option 適用型の actual を `P3-TYPE-MISMATCH` で確認する予定です。基点では10件とも正例と同じ入口で止まり、規範拒否には未到達です。

**既存の期待。** P791 の `standalone_option.nl`／`option_function.nl` は基点で exit 3／`ARRAY4-FORM-UNSUPPORTED`。現行の正例とし strict native を確認します。別の `indirect.nl`、`copy_array.nl` は Array4 形状の負対照、array arity 3/5 と wrong type は既存の semantic 診断、one/two は CHECK/C17 正例。既存の fixture と freeze の bytes を維持し、通常 CTest に接続します。

| source | bytes | SHA-256 |
|---|---:|---|
| constructor-unknown | 62 | `5b3735d1feb8b31baaee495345c06a9dba66da773569310c6b6c746db18a8095` |
| constructor-wrong-variant | 70 | `4fd8de2cd6a24ffc607fc7403702cb18fc450292b518fc130237da1ea8fdb7af` |
| duplicate-arm | 131 | `b680779019f7d730c14e2efde8da16967688a7ae00adf94ea71b6a84f3d76dc3` |
| missing-arm | 93 | `f64b4adeef7ea58acb107d0288f3f45baab13a0257234e644c993c77dfaae7a8` |
| none-binding | 111 | `2da06c58c98f764edb852439d733f54427c8d207fafa20dbfea6bf657fce6245` |
| none-with-payload | 66 | `814d9dcbfab4f38f07373eb435690508c4830d465ce443dc9ffe8fc9c807c575` |
| some-without-payload | 62 | `b95b4ae9ed18248e5e27022da3e9565444fe1fbf32f5e69e440feb501c41bace` |
| some-wrong-payload | 70 | `7ce35dcfdd339f377cc19627d31e4ec13495d8e82791b65055c9cd33cd7147f0` |
| spec-construct | 367 | `51815fd6ca4e06dc6a365d5f3f87c91bd26c6c46d0c2d05fbf2202fcf0620517` |
| u8-transport | 861 | `927ef73fa309f8f09d2fd6e999948f89e0a8b0d5fd3a773df23f664ac4b654f9` |
| usize-transport | 923 | `5db77b30ac1042f004a8fd2582b8797e438c85a72137e9f8031df7612a3fb8ad` |
| wrong-actual | 99 | `3b458b96bbc15a9dbacf0c8d00e8255c2d8453fbe6a6451cb3f1acb64ea3cd94` |
| wrong-variant-arm | 110 | `b613d933f73a5cf39da0f19aae2581a90bba5e2b94063bf18ac7bc2cf77b7949` |
| p791-indirect | 104 | `4a464aa08bcfaaf649415d099e080df0898e24c536f91c65cfd4184cd7b47249` |
| p791-option_function | 71 | `84f795b8bb7edcc96b8477c3bf0fe93edcb8909e1f962ea0200a1be3385fb284` |
| p791-standalone_option | 49 | `93491a2392c7cb6b6db275682215da9c195521f2879472615bbe5b3bc98b0141` |

**実装方針。** u8 の既存 Array 要素と同じ nominal Option を使い、usize も同じ intern と variant metadata から構築する。ordinary scalar Result の既存の unknown tag、Copy、call/normal join、arm world と発行前検証を共有する。定義の formal に variant を仮定せず、各 arm が所有する evidence と actual の型・world・payload を再照合する。C17 の carrier は実 tag と該当 variant の payload を記録し、None では payload 式・arm binder を発行しない。両型とも既存の最適化と型 layout 制約を守る。既存 Array4 の read/update と範囲外の issuer・scope は分離したまま測る。

[独立 R の匿名基点 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2319#issuecomment-7830917120) を個別 GET。先行正例6件の停止は Option/Array の入口の診断2件と名義 sum 宣言4件、規範負例2件も意図した診断には未到達です。C の選定は両題目に共通する値渡し・実 variant と C17 carrier を有限に開く Option。この記録は匿名基点、P の固定対照、採用後 holdout の3集合を区別しています。
