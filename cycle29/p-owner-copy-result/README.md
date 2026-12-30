# 第29回 Track P　独立した所有者と通常Copy積の結果

候補は `71605e1319168de2ce6b0e5856cc455cffc1ea03`、tree `09cd41e64bb9ed699231794cd61cd99b01f1d110`、親 `c35dbc9cb741cd3676987991e98ae2c247879393`。既存の通常Copy積結果を、元の所有入力をすべて終了する関数にも認める。終了の検査、出自照合、C17生成器の結果規則は同じ。公開のCopy積回帰では異なる二つのu8、明示Returnと通常退出、両方空の引数、二つの確保位置の失敗を扱う。元の片方を終了しない対照は `P5-SCOPE-OBLIGATION` で両入口とも拒否し、名前付き出力を保持する。

通常の `--check` 及び `--emit-c17-to`、名前付き出力の保全、GCCとClangによる厳密C17 O2及びASan＋UBSanを照合した。既存の所有入力とループ退出の回帰を同じ候補に含む。公開九入力ではm1・h06・h17が両入口で受理、他の六本は固定基線の診断を維持する。新たな運用上の採否と必須Full CIはC担当。

再現は固定候補のcheckoutで `python3 tests/p2557/holding.py NEWLANGC HOST_CC SANITIZER` および `python3 ci/minimum/corpus.py NEWLANGC`。動作確認と通常比較の中で非公開R原本を使用していない。
