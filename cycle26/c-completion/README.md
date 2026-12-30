# 第26回の完成判定の基線

基線は `569d7452c85284e4d437b567eda9417f9938abb8`、tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`。GCC 14.2のfrontend-only Debug（`-O0 -g0`）の共有CLIを使用しました。`clauses.sha256` は使用したドライバーとCLIのSHA-256です。 [固定ドライバー](https://github.com/wakairo/NewLang_Evidence/blob/ff05d28bcdcd268d70e0d70657f61653743f4bcc/archive/cycle17-clauses/clauses.py) [前の適合表](https://github.com/wakairo/NewLang_Evidence/blob/4a86faf415efe7b100d230dcf45c60bd405f3966/cycle21_gaps/clauses-8df83439.md)

`clauses-569d7452-first.md` は未変更のドライバーの最初の出力です。旧V/Eの99行からE7の `consume_array` を外すと、旧判定を満たす96行、§18.1cの実装修復1行、§5.3の負例根拠の不足1行です。旧判定の `compiles` や `not asked` は、その行で選んだ入口までの結果です。 `baseline-matrix.tsv` は全V/E行の分類と実測値。追加A・別の精度観測Bは最初の出力に含めました。

旧§18.1cの正例は、既知Noの旧値を分けた非到達のHeld腕の全体分解で `P5-AGGREGATE-VALUE-UNSUPPORTED`。元source、CHECKと名前付きC17の標準エラー、exit値を保存。両入口で出力の番兵は同一でした。旧負例も同じ診断に止まるため、終了責務の検証には使えません。

予約語の調査用に、`Some(let)` と `Some(u8)` の小さい独立負例も固定しました。この形では `P12-RESERVED-STRUCTURAL-NAME` と `P10-RESERVED-NAME` に達し、助言役の別の組合せにある `P3-INTERNAL` は再現しませんでした。
