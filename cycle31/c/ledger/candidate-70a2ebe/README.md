# 第31回の固定採用候補のC再照合

#2656のHEAD `70a2ebe68041662039d129723578845e6eb7a626`、実base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、仮合成 `218b06da80230b9f51f5f8fd534b83c480508e6c`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。固定HEADで再ビルドしたGCC14 Debugのnewlangc SHA-256は `b1bceca09b00959f748bc195f5878cea56a7c05db6eb5004277aa9eed250b64b`。

[Mの確定分類](https://github.com/wakairo/NewLang_Evidence/blob/9608d9f5aa804edc5dc6df5fd170324679b81ffb/cycle31_m/PUBLIC.tsv)を[公開原本](https://github.com/wakairo/NewLang_Evidence/tree/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f)104件の記録に対応させた。版内正例74/74は通常CHECK、名前付きC17、厳格GCC14 C17、通常nativeまで成功。目的の版内負例17/17は両入口で拒否と出力保全。現行版が追加した構文3件とDeferredの観測は別の分母に残す。拒否25件は既存出力を保存。先行の固定観測と、全104件の入口・先頭診断・通常実行判定が一致した。CLI追跡3,055件も全合格。 [104件](public.tsv) · [分類別集計](public-summary.tsv)

旧28の正22件はすべて通過。負5件・Deferred 3件は両入口で拒否、既存・新規の出力を保全。負例のうち目的の層に到達したのは4/5。残り1件は実AllocationとStorageが異なるBackingRegionなので先の層で正しく拒否する。旧29の7系統はptr 1/1、HeapArray 6/6で、通常・確保失敗の実行20/20、対照7件の拒否と出力保全も再確認した。 [旧28](old28-aggregate.json) · [旧29](old29-aggregate.json)

[#2655の有限タグと確保失敗](../candidate-9bc408e/README.md) · [swapの到達条件](../after-calls-70a2ebe/README.md) · [同じHEADのRの独立24件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243697222) · [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243454593)
