# 第35回の道具（P型と診断）：守りの試験、終える権利の仮引数、試験の分割

報告は NewLang_Compiler の #2687 issuecomment-8299412179、#2689 issuecomment-8299507799、PR 2694。守りの番号は、L1〜L14 が PR 2683、I1〜I12 が PR 2682 の規則（Fの `mutloop34.py` と `mutissue35.py`）。

パスは作業用の `/tmp/q`、`/tmp/w/mu`（srcの写し）、`/tmp/b/m`（その組み立て）のまま。使う前に直す。

| 道具 | 使い方 |
|---|---|
| `mk.py`、`extra.py` | 守りを1つ外す変更の定義。`extra.py` のT、U、Vは「そこに来たか」を言う版 |
| `mkp.py 名前…` | 守りを1つ外した `newlangc` を並べて作る（4個で約10秒）。`semantic_check.c` だけを組み直す |
| `diffm.py 名前…` | 約5,000本で、外した版とmainの答えが違う物を探す |
| `reach.py 名前…` | その守りに来る例を探す |
| `red2.py` | 2つの版の答えの違いを保って、例を小さくする |
| `outl.py` | 後始末（`destroy` と `deallocate`）を関数へ移し、検査とCの答えが変わらない事を見る |
| `aud.py` | 同じ集合を `--audit-summaries` で流す |
| `secs35.py` | 分けた試験の秒を、2つの `seconds.tsv` に入れる（分け直しにも使える） |

`diffm.py`、`outl.py` が読む集合 `/tmp/q/corp/` は入れていない。Fの `f2665/`（loops34、shared34、rights35、neg34）と、コンパイラの `tests/` の例から作った物。
