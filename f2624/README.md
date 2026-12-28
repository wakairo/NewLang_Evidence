# PR 2624（合流の後に残す事実、配列まるごとの書込み、受け取った持ち主を返すくり返し）を審査する道具
- `keptfuzz.py 種 本数 候補 [基準]`：知る→書く→頼る、の乱数。直和の payload と、配列まるごとの両方。受理した物を clang の trap つきで動かす
- `botharms.py newlangc…`：両方の腕が同じ形で書く合流、2,250本
- `ownret.py newlangc 種 本数 [基準]`：LifetimeDomain か、それを持つ struct を返す。`heapret.py`：HeapArray（長さと中身に頼る）。どちらも ASan で動かす（PATH の先頭に gcc-14 を gcc として置く）
- `handret.py newlangc…`：手書きの悪い例
- `mut.py`：入れた欠陥6つ（場所は中に書く）
