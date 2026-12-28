# PR 2618（持ち主を持つstructの欄、借りた直和の中身の欄、くり返しの中のreturn）を審査する道具

- `hand.py newlangc`：手書きの良い例と悪い例
- `ownfuzz.py newlangc 種 本数 [基準]`：持ち主（HeapArray、LifetimeDomain、AllocationとStorage）を持つstructの欄を貸す、書く、移す、終わらせる乱数。受理した物を ASan と UBSan で動かす
- `sumfuzz.py`：借りた直和の中身の、入れ子のstructの欄。引数は同じ
- `retfuzz.py`：くり返しの中からreturnする関数が、持ち主を終わらせる、返す、作り直す乱数
- `mutown.py`：新しい所に入れた欠陥15個。道具が気付くかを見る
- `emit-gap.nl`：検査は通るのにCにならない最小の例（c686861d）
