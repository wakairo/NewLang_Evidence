# 仕様との差分（#2548 の T-1、2026-12-26、main `3ec29202994b3732206a35dd55a0ecbad39bdb26`）

[table.md](table.md) が表。ほかは、表の数を作り直す道具と結果。

- `pairs.py` → `pairs-3ec29202.md`: 原因ごとの、代表の正しい例と、1か所だけ違う誤った例。
- `small.py` → `small-3ec29202.txt`: CHECKは通り、Cにならない短い普通のプログラム（G1）。876本の全部の組合せ。
- `limits.py`: 資源の上限の表。
- 既存の `.nl` の全部をCにした結果は `../cycle15-sets/baseline-3ec29202/toc-nl.md` と `toc-nl.tsv.xz`（通った行は省いた）。作り方は `../cycle15-sets/toc.py`。
