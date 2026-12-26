# 仕様との差分（#2548 の T-1、2026-12-26、main `3ec29202994b3732206a35dd55a0ecbad39bdb26`）

[table.md](table.md) が今の表（Mの判定とCの裁定の後）。[table-first.md](table-first.md) は、初めの表（後から足した機能、仕様の外、上限はこちら）。ほかは、表の数を作り直す道具と結果。

- `pairs.py` → `pairs-3ec29202.md`: 原因ごとの、代表の正しい例と、1か所だけ違う誤った例。
- `small.py` → `small-3ec29202.txt`: CHECKは通り、Cにならない短い普通のプログラム（G1）。876本の全部の組合せ。
- `limits.py`: 資源の上限の表。
- 既存の `.nl` の全部をCにした結果は `../cycle15-sets/baseline-3ec29202/toc-nl.md` と `toc-nl.tsv.xz`（通った行は省いた）。作り方は `../cycle15-sets/toc.py`。
- `f100.tsv`: 受理したのにCにならない101本（一覧はFの #2543 のコメント）の原因。`left.py` → `left-3ec29202.md`: 原因ごとに、今いくつCになるか。
- `r8-right.nl`、`r8-wrong.nl`: R8の例。`tests/p2199/fixtures/LT-same-true.nl` の `LiveTail` を、利用者の `struct` に替えた物。
