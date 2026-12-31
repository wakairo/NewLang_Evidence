# 第31回 #2656 の統合候補

候補 `9bc408ea114c177b742dd098427b875ca4b28e6b`、tree `7189d3ed675544cf3b4eda942fd9d897510d3adc`、実base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`。GCC14 Debug frontendのSHA-256は `f1e116007cfcd20963d7c757419f7a8c0d201f8d64f1837f619f39cb5926d959`。

旧22正例と旧7系統（ptr 1、HeapArray 6）が両入口、厳格C17と必要な実行まで全件通過。旧7系統の確保失敗を含む実行は20/20。負5件とDeferred 3件は全件拒否、既存出力保全・新規出力なし。目的規範に達する旧負例は4/5。残る1件は、実AllocationとStorageのBackingRegion不一致で先に拒否される。 [旧22・負5](old28-aggregate.json) · [旧7](old29-aggregate.json)

通常CLIの3,055件の退出・先頭診断が期待と一致。拡張p2557 holdingはGCC14 UBSanとClang23 ASanで成功。二つの無責務タグを持つ公開原本と、戻り値を0、1、5、6に固定して観測する独立対照を通常CHECK・名前付きC17で確認した。値と解放順は3回の確保の成否全8通りに対してGCC14とClang23 ASanのそれぞれで成功。ファイル `results.tsv` の2列目はbit 0＝第1Letter、bit 1＝第2Letter、bit 2＝一時HeapArrayの失敗。第2Letterと一時HeapArrayが失敗した場合は、Deniedの値1を観測した。 [記録](distinct-tags/results.tsv) · [公開原本](distinct-tags/public.nl) · [実行器](distinct-tags/measure.py) · [Mの裁定](https://github.com/wakairo/NewLang_Evidence/blob/757ac7f4a040538037fd2cce77795f954d6d12c6/cycle31_m/continuation/README.md)

実行器は検証用ディレクトリにこのサブディレクトリをコピーして、`python3 measure.py /path/to/newlangc /path/to/gcc-14 /path/to/clang-23` で再実行する。最後の引数はASan対応のClang。両言語の比較試験の独立結果は別に記録する。
