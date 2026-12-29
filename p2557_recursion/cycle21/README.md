# 第21回の適合の変更（#2557、PR 2618、2622、2624）を試した道具

どれも、正解をコンパイラから取らない。`NEWLANGC` は組み立てたコンパイラ。要約に関わる物は、`-DNEWLANG_SUMMARY_ENTRIES=never` と `always` の両方の組み立てで流す。

| 道具 | 見る物 |
|---|---|
| `placefuzz.py NEWLANGC 種 本数` | 貸した場所の、欄ごとと丸ごとの読み書き（PR 2618） |
| `joinfuzz.py NEWLANGC 種 本数` | 片方の腕だけが payload の一部を書いた後に残す事実（PR 2624） |
| `linkfuzz.py NEWLANGC 種 本数` | つながった3つのノードと `unchecked ref_from_ptr`。約束が破れたのに記録に無い物を探す（PR 2622） |
| `aliascalls.py WORKTREE NEWLANGC..` | 同じ場所を指しうる2つの `ref` を、要約で進む関数へ渡す形（PR 2622） |
| `checkemit_all.py 新 旧 新.tsv SETS CORPUS` | 検査が通る物が、全部Cになるか（`five.py` の集合） |

- `bad-b9.nl` と `continue-hands-on-a-dead-ptr.nl` は、作者の約束の違反として受理し、記録に出すのが正しい例。
- 学んだこと：PR 2620 と 2622 は、それぞれ単独では正しく、合わせた時だけ誤受理が1つ出た（Track Fが発見）。候補は、先に入る物と合わせた版でも流す。
- `joinfuzz.py` の「can touch, but never does」は、範囲外に届きうる形だが、試した入力では届かなかった物。

## `s30/`：第18回の原本S30を通す試作（mainに入れなかった）

`s30.patch` は main `fb131b48` にそのまま当たる。短い探し方を先に32回で切り、厳密な決め方を先に試す。S30は通るが、43,269本で、失う受理2、時間の線を超える物32、メモリの線を超える物6が出た。証明の仕事の上限（400万）に届く物を通すために仕事を小さく数える部分は、上限を上げるのと同じなので、そのまま使わない。`.nl` は、S30（`orig.nl`）から1つずつ外して原因を絞った物。
