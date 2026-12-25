# 普通のバグで、AIの点検の見逃しを測る

`PLAN.md`（決まり、くじの前に固定）→ `ORDER.txt`（くじ）→ `SCREEN.md`（選別）→ `top/`（最初の段）。
最初の段は、`top/run_top.py` をオーナーのPCで走らせる。結果は `top/results/RESULTS.md`。2段目は `PLAN2.md`、`small/results/RESULTS.md`。3段目（`PLAN3.md`、`medium/`）は、まとめて測る格子（`PLAN_GRID.md`、結果は `grid/results/RESULTS.md`）に入れた。本番の案は `PLAN_MAIN.md`。

- `top/prompts/`：渡す文。上流のソース（git と util-linux は GPL-2.0系、coreutils は GPL-3.0以降、glib は LGPL-2.1以降）の写しに、名前の置き換えをしたもの。
- `top/make.py`：文を作る道具。`UPSTREAM.txt` の版をbareでcloneした場所を渡す。
- `top/KEY.md`：正解表。`top/test_run.txt`：外へ送らない試験の結果。
- 確かめていないこと：不具合は動かして再現していない（上流の修正と回帰テストの記録による）。本物のAPIには送っていない。

メモリ・後始末の誤りだけを、開発用の21題材で測る段は `PLAN_MEM.md` と `mem/`。本番に使わない開発用の題材の調べは `dev/RESULTS.md`。
