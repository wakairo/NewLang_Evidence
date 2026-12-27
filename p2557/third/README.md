# 普通のPankプログラムが通る割合を上げる試作（#2557、第18回の準備）

mainには入れていない試作です。`patches/` は、P3の試作 `8eab5503`（NewLang_Compiler の branch `claude/project-thread-rlupfl`、main `9f7aa67a` の上）の上に、番号の順に `git am` で当たります。

| 番号 | 中身 | 引き受け |
|---|---|---|
| 0001、0002、0003 | 試作1：符号つき整数の和と差、変数どうしの掛け算（`y * w + x < h * w` を含む） | P3へ渡した |
| 0004、0005 | 試作2：符号つきの商と余り、正だと分かる差での割り算 | P3へ渡した |
| 0006 | 試作3：固定配列を `if`、`match`、`return`、くり返しの出口と変数で選ぶ | P |
| 0007 | 試作4：2つの `HeapArray` から選んだ後の長さ | P |
| 0008 | 試作5：配列の要素の直和を、関数に渡す、`match` で読む（途中） | P |

`tools/` の台本は、先頭のコンパイラの場所を引数で受けます。

- `relfuzz.py NEWLANGC SEED N [BASE]`：8ビットの式と確かめの乱数。全部の入力で正誤を決める。試作1と2の用。
- `lenfuzz.py NEWLANGC SEED N [BASE]`：`HeapArray` を選ぶ乱数。試作4の用。
- `nestfuzz.py NEWLANGC SEED N [--run K] [BASE]`：くり返しの中のくり返しの乱数。Pythonの模型と比べ、K本に1本をCにして動かす。
- `refuse.py`、`runok.py`：標準入力の一覧を、断るか、Cにして ASan/UBSan で動くかで見る。
- `same2.py`、`nlcmp.py`：公開の集合と `.nl` の判定を、2つのコンパイラで比べる。

`ordinary/` は普通のプログラム24本、`small/` は小さい例です。名前が `bad` か `al` で始まる物は、断るのが正しい例か、2つの引数が同じ場所を指す例です。
