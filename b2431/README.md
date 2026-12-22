# #2431 Track B: 証明済みの事実の台帳と停止原因

コンパイラは NewLang_Compiler main `e39871c649e3e5f8b8540242664f070107b38fd9`（frontendだけのRelease build）。Bが作った入力だけで、独立Rの入力・期待値は見ていない。

| Path | 内容 |
| --- | --- |
| `facts/` | 範囲（0〜9）と非ゼロ（1〜9）の事実を、運び方 `carrier` × 使い方 `use` で組み合わせた例。`drop-*` は拒否すべき例 |
| `facts.txt`、`facts-table.txt` | CHECK、C17、native（O0／O2）の結果と、その表 |
| `asym/`、`asym.txt` | 同じ事実でも、整数型・演算・書き方で結果が分かれるかを見る対 |
| `tools/` | `facts.py` 生成器、`run.py` 実行器、`tab.py` 表 |
