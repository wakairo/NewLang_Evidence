# Track P #2297 · slot 修復

Pank Minus 0.8。保護 main c6ff814902310d1c22f786c1105f7122059e8738。Draft #2298 の旧 HEAD 691d3aef5499105be6ec0ce2729a87947b83a894、tree f0ebcd34aa1fe5da050a18db01867393955c8db3。

- C 指示 7766344915 と訂正 7766427763。REPAIR ACTUAL 7766923666。編集前の REPAIR FIRST 7767004304。元の #2297 実装サイクルの証拠は別の固定コホートにある。
- `cases`、`fragment-cases`、`predictions.tsv`、各旧 pin の生ログと compiler digest は編集前の比較。両 pin で後段 C17 から拒否された `usize-local-guard` の当初予測は保全した。公開 source-fragment API は独立 probe で測定した。
- 修復版では、通常減算の十分な局所範囲が得られない場合に、実 operand の Copy 起点へ一つの帰納下限を結び付ける。CHECK の entry frame と実 initializer、到達 Continue ごとの同じ slot を照合し、C17 は所有された header と同じ slot の実引数を再検証する。順序付き artifact の記録とは別に、既存の scalar slot の適格性で値域の適用を判定する。
- 修復 HEAD 2a4562adba5202e74493d1de816d978e0b387471、tree 3450de033a3a8ab2dc6b3db2aca801d833860ed2。修復差分と PR 全体差分を別ファイルにした。
- `final-native-gcc` と `final-native-clang` は strict C17 O0/O2 と native 実値・評価回数、CHECK・拒否時の出力保全、source-fragment を記録する。追加の slot と同値負対照は `supplementary-native`。最終 inventory と全件ログ、選択 sanitizer と公開 CI の識別子は別ファイルで確認できる。

[Issue #2297](https://github.com/wakairo/NewLang_Compiler/issues/2297) · [元の固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/587e4608156dd4ca721ed0c6dad2fa5c9501f6fa/p2297)
