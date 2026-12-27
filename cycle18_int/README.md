# 第18回の統合の試し（#2585）
- 合わせた版：NewLang_Compiler `5c4acd41c06dfca09ec5fcc3a31718178a0a1064`（branch claude/project-thread-e26tky）。
- `mix.py NEWLANGC 開始 終了`：演算子、`!`、`assert` の中の計算、入れ子の if を混ぜたu8とi8の乱数。受理した物を、値の組2,744通りで解釈器に通し、範囲外や0での割り算があれば FALSE ACCEPT、`UNENTERED-ARM` の注記と違う道に入れば ENTERED と出す。
- `four2.py`：main、演算子と診断、そのほか、全部の4つのコンパイラで、終了コード、最初の番号と行、Cを比べる。`NEW` は、合わせた時だけの答え。`LOST` は、mainが受理して合わせた版が断る物。中のパスは手元の物なので、直して使う。
