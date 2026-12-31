# 既知条件で選ぶ所有結果のフィールドの長さ

隔離回帰で残ったHeapArray系統に対し、新たに書いた公開対照。`selected-owner-field.nl` では、既知の直接関数が同じCopy条件で、長さの異なるHeapArrayを持つ具体積から一方の実元を返す。返却した積の直接フィールドへの貸出しで、長い側だけの添字を使う。元の実Allocationと長さは呼出しと各到達辺に対応する。 [Mの下限判断](https://github.com/wakairo/NewLang_Evidence/blob/9608d9f5aa804edc5dc6df5fd170324679b81ffb/cycle31_m/VERDICT.md#第29回の隔離7系統の追記)

基線 `677dd17f` と `#2652` の固定HEAD `79541b5c` は通常CHECK・名前付きC17とも3、先頭は `SPAN-ELEMENT-BOUNDS`。同じ元のflagを直接使う `direct-control.nl` も拒否。現在のspanの長さを直接確かめる `length-guard-control.nl` は固定候補で通常CHECK・C17・厳格GCC14 nativeがすべて0。第29回の隔離集計にこの公開対照を加えない。
