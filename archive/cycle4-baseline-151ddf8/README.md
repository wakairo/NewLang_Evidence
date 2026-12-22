# 4回目のサイクル・開始時の基線（Track C）

NewLang_Compiler main `151ddf83937110e6eea45694643f671508b76bc8`。Rの証拠ではない。`a`〜`e` は安全なloop、`n*` は危険なloop。`run.sh` の列は、CHECKとC17の終了コード、strict GCC O0／O2の実行の終了コード、最初の診断。

結果：安全な15例のうちnativeは `a1-carry`（loop引数で持ち回る形）の1例だけ。危険な4例はすべて拒否されるが、3例は安全な例と同じ `P14-LOOP-PRECISION` で止まり、目的の検査には届いていない。
