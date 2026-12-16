# P2290 の短絡・早期 Return の比較実測

固定 C RELEASE [7758393434](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758393434) と [7758423464](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758423464) の P 所有証拠です。固定入力は `cases` にあります。原本の所在は [F CODE-FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2293#issuecomment-7758413535) と [F 初版 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2293#issuecomment-7757596842) です。[P ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758540647) と [初回実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967) を参照してください。

`pin-history.txt` に compiler の由来を記録しました。`comparisons/base`、`comparisons/first`、`comparisons/prior` はそれぞれ修復前の固定 binary で測った21入力の raw です。`comparisons/publish-candidate` は同じ21入力と実引数由来の追加負例について、修復版の CHECK・標準出力・既存出力・未作成出力を収録しています。`comparisons/publish-boundary` は短絡右辺の5拒否対照です。入力と保護 main の比較 raw は `trial-5f5fafc/boundary` にあります。`previous-draft` は直前の引き継ぎで確認した R 原本・ordinary／widening の境界・assertion を修復版で再実行した記録です。

`publish-gcc.log` と `publish-clang-sanitizers.log` は最終 tree の P2290 の62入力と native 評価回数の検証です。`publish-supplemental` は積型 helper の RHS 実評価／未評価と、不変定数 Copy を含む早期 Return における CHECK rollback・名前付き出力保全です。`publish-repair.diff` は公開直前 HEAD から、`publish-combined.diff` は保護 main からの full-index diff です。

`trial-5f5fafc` は公開前の試作と、短絡の既存拒否を揃える途中の比較です。対照の追加を受け、その tree の全体回帰を中断しました。
