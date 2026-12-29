# 公開 S30 原本の補足

固定 `236bb5d` の通常 CHECK と C17 は受理。本体先と要約先の入口も CHECK 0。基点の通常CHECKと固定候補の `--audit-summaries` は72行の `USIZE-ADDITION-PRECISION`。原本を変更せず、GCC14.2／Clang23.1.3 の O0/O2、通常＋ASan/UBSan の8実行で自己検査を完了し、実際の解放順と確保3／解放3が一致した。 [公開原本](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank)

`reserve` の `replace` は、基点の監査でも `Exchange(data)` として収集されている。今回変わったのは本番の定義検査でその要約を使い、`append` と `rejoin` の呼び出しへ持ち回れること。入口順を変える2バイナリも定義の要約は共有する。監査は実体による比較を行うため、その算術診断は残る。算術とループの検査規則には手を加えていない。

安全対照 `counter-overflow.pank` は、同じ構造で `fields` の初期値だけを対象の `usize` の最大値とした。通常、本体先、要約先で CHECK が同じ算術診断を返した。
