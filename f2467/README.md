# F #2467 — 統合候補 `b026fb8a` の確認（2026-12-24）

コンパイラはGCC 14.2で組み立てた（`NEWLANG_FRONTEND_ONLY=ON`）。通常版と、ASan＋UBSan版。

| ファイル | 内容 |
| --- | --- |
| `return_mark_uaf.nl` | **誤受理。** CHECKは0、実行すると解放後の使用 |
| `return_mark_fix.patch` | 確かめ用の1行の直し。採用する直しはPが決める |
| `t3.py` `t4.py` | 誤受理が出る回数の走査と、実行での確認 |
| `t1.py` `t2.py` `t5.py` `lim.py` | 狙って書いた例と、以前からの制限の測り直し |
| `fz.py` | 乱数の生成器と、答え（全部の選び方を順に実行する、コンパイラを使わない判定） |
| `fz2.py` `fz3.py` | `loop` 、多数の `return` 、入れ子の分岐と関数を足したもの |
| `mut.py` | 正しいプログラムの責務を1つ壊す |
| `infeasible_semantic.nl` `no_output.nl` | 誤受理ではない所見の例 |

道具は `/tmp/w`、`/tmp/bfast`（通常版）、`/tmp/bcand`（ASan版）、`/tmp/cand`（候補の写し）を使う。`lib.py` の先頭で変える。
