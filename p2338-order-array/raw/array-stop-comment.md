## P ARRAY/SPAN · STOP C

実基点 `06551992b3b22aa69e22d0e0a208da1550b597a3` / Minus 0.7。私有の Array 候補 `8be66fd67ae9684146a5a3109cf23c4f40c6d3ab`、tree `2f8949bdcec89e55b53f9a50a7d26a7ef97cbf27`、親 `9d28e501bbbb1632b3ef1f5dccd3c02b69cb5e67` と差分・原ログを保全しました。

- 到達済みの対照は `Array<Option<u8>,4>` の実値の Copy と置換、`Array<u8,2>` の値引数／Return、`Array<bool,0>` の構築と length 0、実 index での読取り、1子に絞った書込みです。旧値 61、current 73、sibling 17、Copy 元 61 を実 assert で確認。別 index・空の読取り・read mode での書込み・loan からの escape・型／長さ違いは出力前に拒否。複数子の可能性が残る書込みは現時点で `P7-SINGULAR-REF-PRECISION`。
- **重大所見は `subspan` の実引数評価順です。** 初回対照 SHA-256 `ac767147f935c7d2349b9f98da91c603398e0a582285478fc79d7a1c2d84da4a`。Array は `[21,93]`。offset は初め 0、第3引数の実行中に offset を 1 に書き換え、count 1 を渡します。CHECK 0、C17 出力 0、strict GCC O0 の native は assertion failure（134）。生成 C SHA-256 `091c0dd2a8c7b8b893b256ff55c498dfd21095dadf2e68a120e9fc4a371dde5f`。生成 C は格納の後に第2引数の変数を再読し、期待 21 に対し添字 1 の 93 を選びます。bounds が成立していても、同じ実引数の値を使う条件を満たしません。
- 当初の `p534 two_some`、`p2050 two-some/nonliteral`、`p791 copy_array/indirect` は、既存実装の initializer／Copy 範囲の不足でした。凍結 source と旧結果を保持しています。arity、element 型違い、mode・scope・bounds は拒否境界です。Array 差分と対応する現行ハーネス変更は私有保全し、公開対象から外します。

比較・算術・ループは別コミットで、Array/span の値発行や生成パスに依存しません。C RELEASE の分割裁量で、資格化済みのこの増分だけを単一 Draft として公開準備します。Array 側の修復と再資格化は C に返します。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2338) · [変更前 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860509982)
