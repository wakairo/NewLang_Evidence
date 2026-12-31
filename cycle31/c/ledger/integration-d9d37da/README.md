# #2653と#2654の中間統合

候補 `d9d37da3cfb5132922cd4c6b70a52666787dd294`、tree `aebe6e681a9cd19005b3c86f275fa808a746aa8a`。#2652の `79541b5cbd96fc00486ea168d9438142c9bd06c9` の上に `a54624f91e739a17f2e5b36ad2008c7c7ce16068` と `68d19ba389817ef27ef3cbe9494b7284d68acc86` の差分を統合。GCC 14.2 DebugのnewlangcのSHA-256は `78aca396679b906dcbccb27203d10f36d6fb98dd2c1fac890187d5ce89dde2e3`。

通常CHECKとC17の終了・先頭診断は追跡3,055件全件一致。拡張したp2557 holdingは厳格GCC C17とClang 23.1.3 ASanで終了0。旧28の正22/22、負5/5とDeferred 3/3の拒否・出力保全。旧29のptr 1/1、HeapArray 6/6、通常・確保失敗の全20経路成功、対照7/7の拒否・出力保全。集計は各回の凍結原本の試験スクリプトで作成した。 [旧28](old28-aggregate.json) · [旧29](old29-aggregate.json)

この中間統合では後続の直接呼出しを別C17へ特殊化する形をまだ出力できない。Mの版内裁定に従い #2655 で扱う。#2654には通常mainとCライブラリ入口の差を保つ追補を予定。 [#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654) · [#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655)
