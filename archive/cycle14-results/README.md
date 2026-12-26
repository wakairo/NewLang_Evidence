# 第14回の測定（PR 2541、`50f36df8` と `e0939c0e`、2026-12-26）

`50f36df8` は1回測った。`e0939c0e` は、CHECKと生成Cが同じことを `own` の3,516本で確かめ、`run_call.py`、`rules_*.py`、`check_pairs.py`、入口の集合を流し直した。

| ファイル | 中身 |
| --- | --- |
| `pairs.md` | `call` と `own` の全部の対（CHECK） |
| `own-public.md`、`own-hidden.md` | 確保の失敗を入れて動かした結果 |
| `uncalled.txt` | `main` を空にした数え方 |
| `rules-call.md`、`rules-own.md`、`run-call-e0.md` | 規則と、Cと組んで動かした結果（gcc-14、clang） |
| `verdict.txt`、`same.txt` | 第8〜13回の集合で、mainと判定、診断、生成Cが同じか |
| `times.md`、`times.tsv` | 検査の時間（main 926f45df → `50f36df8`） |
