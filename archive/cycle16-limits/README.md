# 検査の上限（第16回、#2554）

`joins.py` was added after the review of PR 2565 found a loss that `noise.py` cannot see: values that pass through arms, divisions and remainders. `python3 joins.py BASE CAND 30000 2` finds 11 lost programs at e72a2447 and 4 at e15912d6 (`lost/`, with a shortened form of each).

`noise.py NEWLANGC …`: 関係のない比較を足しても、検査の答えが変わらないかを、鎖の長さ、操作、比較の形、数の総当たり（12,288本）で見る。答えが「断る」から「受理」に変わる物を全部並べる。Fの見つけた形は、`never` と `dense` の組に入る。
`noise-main-p2565.md`: main `56c8f060` と PR 2565 `e72a2447` の結果。
