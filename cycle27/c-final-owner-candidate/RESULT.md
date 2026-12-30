# 第27回の統合候補をCが再照合

[#2646](https://github.com/wakairo/NewLang_Compiler/pull/2646) の生産ソース、試験、corpusはPの固定 `557e84431a1cc651b0e451183433fa53c7e5d4ed` と一致する。CのCLI再測定はこの固定版のGCC 14.2.0 Release frontend-only。 [完全SHAと実行ファイル指紋](refs-and-binaries.txt)

- 18組の普通のCHECK、名前付きC17、GCC strict nativeはptr側18/18、HeapArray側17/18。15のHeapArray側のみ既存Deferredに当たる。両側が版内の17組は両形式17/17。固定の拒否対照は期待どおり停止し、既存の名前付き出力を保持。 [行別結果](paired.tsv) · [Mの適合範囲](https://github.com/wakairo/NewLang_Evidence/tree/1262dcebdb18302bdf9ef4147f77d9d3fcee59fc/cycle27_m)
- 台帳の固定原本6本とM対照7本を同じ版で通常CHECKと名前付きC17で確認した。Mの実行対照はGCC 14.2とClang 23.1それぞれ52件で一致した。入口差の原本の成否は別に保持し、83/9の実値を期待する修正対照で確保の全結果を確認した。 [入口の個票](m-checks.json) · [実行の個票](m-native.json)
- 固定550本の本体非参照の測定で通常受理421本、129本拒否。通常の終了値または先頭診断の差は0。基線と同じ観測差分と入力順を使った。 [本体非参照集計](body-observer-summary.tsv) · [固定入力・観測器・再現手順](https://github.com/wakairo/NewLang_Evidence/tree/71785eae2952a53df18a819a1ad795090f206c99/cycle27/c-body-observer)
