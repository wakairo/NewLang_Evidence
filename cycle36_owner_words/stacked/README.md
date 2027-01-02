# 順2：持ち主の土台と語Aを、順1の上に重ねた版（#2596）

Track P（本線）、2027-01-02。コンパイラの枝 `claude/project-thread-ie821s` の `f0e4b23e`。
中身は `b0c857a5`（順1のPR 2705）の上に、`ac5638ac` までの4つと語A `3b49c96b` を、衝突なしで載せた物。最後のmerge commitは前の枝の先をつなぐだけで、中身を変えない。

| ファイル | 中身 |
|---|---|
| `no-bodies.patch` | 本体なしの版。`-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always` で組む |
| `exitown36.py` | 持ち主を受け取って返す関数の、出口を軸にした総当たり（653,184本）。正解は `c` の2通りを小さなまねで出す |
| `endlink36.py` | linkを置く事と、その先の根を終える事を、1つの関数の中で組み合わせる総当たり（54,000本）。`exitown36.py` が部品を使う |

どちらも `python3 exitown36.py 基準 候補 [本体なし] -nN` でN本に1本、`show 番号` で1本を見る。
