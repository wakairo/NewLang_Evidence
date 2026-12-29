# 第25回 Track P 所有者ループ

基点は Compiler `50d290adcf5f10e3f7ff2edcc987322e85f63063`。Cycle 25 の公開指示は [C #2136](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8186087791) と [所有者 #2136](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8185993394)。比較入力は [前回の所有者ループ](https://github.com/wakairo/NewLang_Evidence/tree/6d2467b53e80cd70fa8850dc3e79216e427344bb/cycle24/p-loop)、[advisor](https://github.com/wakairo/NewLang_Evidence/tree/a3ea17b331827ed499922cec0347e6392d6b41a2/advisor-probes/compiler-27111f44)、[Mの原本](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2) および P の個別対照。各 `inputs/` に実行時点の原本を置いた。

## 早期診断の公開版

[PR #2637](https://github.com/wakairo/NewLang_Compiler/pull/2637) の固定HEADは `4dac60902390753b7f849ae7de9b5469df0d7411`、tree `7d7e0994218edb8cb1ee31578cef103c4e50c35b`。既存のCopyループ合流へ入る非Copy直和3形を `P3-INTERNAL` から `P14-LOOP-PRECISION` に修正し、有限ループ、元包装を保つループ、組み直すループの3個を回帰登録。普通のCHECKと記名C17出力の比較41形、台帳3030件をGCC14.2 Release frontendで照合した。登録回帰をGCC14.2通常構成とClang23.1.3 ASan+UBSanで実行した。基点と修正後のログは `diagnostic/`。

採用後のmainは `34a0c9efbb37f42fcb3c612f00dcac343d179876`、treeは候補と同一です。`baseline/` と `fixed/` は直接比較の部分集合です。`broad/` には41形の固定候補ログ、同一基線コンパイラを使った比較ログと原本を収めています。
