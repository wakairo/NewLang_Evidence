# PR 2624（合流の後に残す事実、配列まるごとの書込み、受け取った持ち主を返すくり返し）を審査する道具
- `keptfuzz.py 種 本数 候補 [基準]`：知る→書く→頼る、の乱数。直和の payload と、配列まるごとの両方。受理した物を clang の trap つきで動かす
- `botharms.py newlangc…`：両方の腕が同じ形で書く合流、2,250本
- `ownret.py newlangc 種 本数 [基準]`：LifetimeDomain か、それを持つ struct を返す。`heapret.py`：HeapArray（長さと中身に頼る）。どちらも ASan で動かす（PATH の先頭に gcc-14 を gcc として置く）
- `handret.py newlangc…`：手書きの悪い例
- `mut.py`：入れた欠陥6つ（場所は中に書く）
- `final.sh`：第21回の最後の候補（fb131b48）で流した組の全部（作業場所の道は当時のまま）。結果は #2615。`f2596w/runnew.py` の合計は、大きい引数を返す関数で一周して止まったので、足し算を排他的論理和に替えた
