# Jojiの問い（2026-12-25）への追加の測定

固定した契約の外。`e77ffc07`、gcc 14.2 と clang 18、`compare.py` を3回ずつ。

- `summary.tsv`：3回の中央値の中央。列は、zlibのC（z32は `memcpy`）、Cで1つずつ写す `loop`（z39 は空きの確認をCにも足した版）、2つの長さも毎回確かめるCの `loop`、Pankの写しの中身を `memmove` 1回にした「もしも」。
- z39 には写しが無いので、`memmove` の列は同じ生成Cの測り直しで、揺れの幅を示す。
- `zero.c`、`zero.tsv`：確保して全部を1回書いて解放する時の、`calloc` ÷ `malloc`。中身の仕事が最小なので、ゼロ埋めの費用が最も大きく見える側。
- `variants.py`：比べる版を作る。
