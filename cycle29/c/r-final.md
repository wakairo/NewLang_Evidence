Track: C

## 第29回 最終候補の非公開試験

同じ事前固定（正7本・負7本）を、[#2650](https://github.com/wakairo/NewLang_Compiler/pull/2650) の最終HEAD `17039ebb6c7d59b8919886713a9f2e3962786353` と同じソースのRelease実体 `a218db3355bbdfefe431e777daac8bdd2235792fbfe889c03ba85d0d7c3e995b` で再測定した。基線・先行候補の4/7から、最終候補はCHECK、名前付きC17、厳格C17、通常nativeのすべてで5/7。二つの独立した所有引数の終了が加わった。計画nativeは15/20に到達して全一致、確保失敗注入は10/13に到達して全一致。残るCopy選択・成功結果とHeapArrayの長さの2系統は、両入口で `SPAN-ELEMENT-BOUNDS`。

負例7/7は通常拒否、既存出力保全、新規先非生成。狙った診断に到達5/7、残る2件は範囲の精度診断が先行。入口不一致・内部エラー・構文除外は0。独立Rの全合格線には未達。事前固定 `c2e673b8e865ae77484c19b1a6740f96c5a3929af6f2d29ba1755b9b5e1f952e`、観測固定 `c9b852a1daedc61684cb8d13e55a6c52033e63c912317593fb775aea89ab6adf`。原本と個別ログはR側で保全。 [試験範囲](https://github.com/wakairo/NewLang_Evidence/blob/3668e5748d06c098c2b37d4f340c00adc39ef260/cycle29_m/R-CONDITIONS.md)
