# 旧い専用の経路の棚卸し（#2476、第14回、2026-12-26）

基点は Compiler main `926f45df`、GCC 14、Release。**数えるだけで、patchはどれも製品の候補ではない。** 第13回の道具（branch `claude/project-thread-90ny58` の `p2476/cycle13/`）を今のmainに当て直した。

- `probe.patch`：4つの入口の記録（`NLROUTE=1`）と抑止（`NLSUP`＝止める入口のbit。2、4、8、16が入口1〜4、30で全部）。何も指定しなければ普通のmainと同じ。
- `entries-stopped.patch`：4つを既定で止めた版。全CTestに使った。落ちた試験は `tests-entries-stopped.txt`（110件）。同じ110件は `probe.patch` の版では全部通る。
- `emitter-stopped.patch`：上に加えて、出力器 `nl_checked_c_node` 自体も断る版。落ちた試験は `tests-emitter-stopped.txt`（295件。110件を含む）。
- `log-sources.patch`：4つの入口でCになった入力を `/home/user/w/k/inl/` に写す版。試験が中で作るプログラムを数える（`inline.py`）。
- `route.py TREE COMPILER` → `route.tsv`：file、使う経路、`LiveTail`、`loan_read_ptr`、`ref_from_ptr`、入口1〜4だけを止めた時、全部止めた時、生成Cが同じか。
- `conv.py TREE COMPILER OUTDIR` → `conv.tsv`：`LiveTail` を利用者の `struct` に置き換えた時のCHECKとC17。
- `old31.py`：CHECKは通りC17で止まる31本で、旧い値を書込みの前に読む形に直すと全部通ること。
- `native.py`：書き換えた143本を、旧い経路のCと比べて動かす（終了の値、確保と解放の順、確保の失敗、ASan/UBSan）。
- `add7.py`：関係のない関数を足すとCを書けなくなる物。
- `one-shape.nl`、`shapes*.py`、`ddmin.py`：31本の原因の最小の形と、縮め方。
- どちらの全CTestも、ほかに `p694_named_output` が落ちる（rootで動かしたため）。一覧からは除いた。
- 2本目の候補 PR 2540（`e653ed9c`）に `probe.patch` を当てて測っても、165本と分類の数は同じ。
