# 第22回、資源とV07原本のC再測定

## 通常上限のまま局所ptr候補を比較

基線 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` と候補 `c222b1a9a62d7f00013fcd9ea4a7540673b68c24`。どちらも GCC14.2 Release frontend-only、両方 `-O3 -DNDEBUG`。同じCloudと原本でCHECKを基線・候補の順序を入れ替えて各3回。P/Tの検査が並行するため、wallとプロセスのCPUを分けた。G07は全6回受理、V07は全6回 `P3-RESOURCE-LIMIT`。

| 原本 | 基線 user CPU / RSS KiB | 候補 user CPU / RSS KiB |
| --- | ---: | ---: |
| G07 | 12.5072秒 / 1,327,676 | 10.8301秒 / 1,327,912 |
| V07 | 14.6424秒 / 1,443,388 | 14.7200秒 / 1,443,440 |

この二つの原本の交互測定で、候補への一貫した増加は見えなかった。公開編集集合の単回観測とは分ける。

## 診断用の保持値上限でV07の元の処理を照合

Pが上限を変更した診断用ビルドのSHA-256 `3e4e5b817c9b31a45a052346b9da7da832790d8457e45c76f375f57e966e8e99` を照合した。V07は固定原本のままで、通常CHECKとC17生成を実行。strict GCC14.2／Clang23.1.3 nativeは、期待の確保／解放18／18と実値のassertを通過。両コンパイラのASan+UBSanも成功した。Pの計測では通常要約で最後まで進んだ主処理の保持値ピークは5,142。この実行は上限の原因を確認する診断用で、現行予算のV07合格欄には入れない。

[公開原本とoracle](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d) · [Pの診断用ビルド](https://github.com/wakairo/NewLang_Evidence/tree/7663df39fce95482439815360dedf453c784ed49/cycle22/track-p) · [候補に対するCの適合対照](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8172388725)
