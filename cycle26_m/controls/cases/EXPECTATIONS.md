# 位置変更の通常ソース対照

`ptr_roles` は独立確保した実 root 二つを同じ配置に置き、反復の Copy flag で読書きの役割を選ぶ。書込みと実貸出は各反復で閉じる。成功時に5→6→7→8、1回目の失敗は責務0、2回目の失敗は初回 grant を実 raw のまま一度解放、二つ成功なら元の ptr・Allocation・Domain それぞれを一度終了する。位置を動かさないため循環する所有者相関の証明は使わない。 [§3.2a–b](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L281-L381) · [§34.9](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L8958-L8962)

`heap_spare_guarded` は助言側の c2 をもとに、予備の確保に成功して実際に交換した反復だけで保持する Copy flag を更新する。初回または二回目の失敗は既存の責務をそれぞれ処理する。三度の交換のどれが失敗しても、その辺では field と flag が保たれる。成功した交換回数が奇数なら前の長さ6、偶数なら4を観測する。 [助言側 c2](https://github.com/wakairo/NewLang_Evidence/blob/670e20b610de4e2890e234fa75a28b5d4037e07c/advisor-probes/compiler-569d7452/swaps/c2.nl) · [§3.2c](https://github.com/wakairo/NewLang_Compiler/blob/569d7452c85284e4d437b567eda9417f9938abb8/docs/reference/NewLang_v0_spec.md#L383-L438)

予想はどちらも通常 CHECK／C17／native 成功。各 C 実行は実際の確保個数と解放個数を照合する。既知の誤りを注入したコードを実行する試験は含めない。
