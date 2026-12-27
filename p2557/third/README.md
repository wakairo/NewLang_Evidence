# 普通のPankプログラムが通る割合を上げる試作（#2557、第18回の準備）

mainには入れていない試作です。`patches/` は、P3の試作 `f6790d66`（NewLang_Compiler の branch `claude/project-thread-rlupfl`、main `9f7aa67a` の上）の上に、番号の順に `git am` で当たります。

| 番号 | 中身 |
|---|---|
| 0001 | 固定配列を `if`、`match`、`return`、くり返しの出口と変数で選ぶ |
| 0002 | 2つの `HeapArray` から選んだ後の、同じ長さ |
| 0003 | 配列の要素の直和を、関数に渡す、`match` で読む |
| 0004 | くり返しの中のくり返しで `continue`。変数の無い `loop ()` の中で、確かめた事実を使う |
| 0005 | 直和を並べた配列に、変数の添字や、`if` とくり返しの中で書く。要素の `match` から `return`、`break`、`continue` で抜ける |
| 0006 | `==` や `!=` で終わる数え上げ（`for (i = 0; i != n; i++)` の形） |

前にここにあった符号つきの和と差、掛け算、商の試作は、P3の `11f5ace3` と `f6790d66` に入りました。

`tools/` の台本は、先頭のコンパイラの場所を絶対パスで受けます。

- `sumfuzz.py NEWLANGC SEED N [--run K] [BASE]`：直和を並べた配列の乱数。全部の入力をPythonで試して正誤を決める。0003と0005の用。
- `eqfuzz.py NEWLANGC SEED N`：等しさで終わるくり返しの乱数。0006の用。
- `lenfuzz.py NEWLANGC SEED N [BASE]`：`HeapArray` を選ぶ乱数。0002の用。
- `nestfuzz.py NEWLANGC SEED N [--run K] [BASE]`：くり返しの中のくり返しの乱数。0004の用。
- `relfuzz.py NEWLANGC SEED N [BASE]`：8ビットの式と確かめの乱数。
- `refuse.py`、`runok.py`：標準入力の一覧を、断るか、Cにして ASan/UBSan で動くかで見る。
- `same2.py`、`nlcmp.py`、`chk.py`：公開の集合と `.nl` の判定を、2つのコンパイラで比べる。
- `whyc.gdb`：CHECKは通りCにならない時、どの関数が断ったかを出す。Debugのコンパイラで使い、`FILE` を置き換える。

`ordinary/` は普通のプログラム24本、`small/`、`sums/`、`equal/` は小さい例です。名前が `bad`、`al`、`b2` から `b4` の物は、断るのが正しい例か、2つの引数が同じ場所を指す例です。
