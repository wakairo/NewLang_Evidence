# 第33回の本線（#2657、P）：選ばれた所有者を1つの値として運ぶ

候補は NewLang_Compiler の branch `claude/project-thread-ie821s`。元のmainは `aabdec00`。

| ファイル | 中身 |
| --- | --- |
| `gen.py newlangc N 種` | 選択を重ねた乱数のプログラム。誤りを1つ入れた版も作る。作業フォルダに `gen/` を作る |
| `native.py newlangc ファイル…` | 生成CをASanとUBSanで、確保を1つずつ失敗させて動かす |
| `cmp.py 前 後 一覧` | 2つのコンパイラの合否、診断、生成Cを比べる |
| `stack.py newlangc` | 選択を1〜16個重ねた時の時間（助言役の `v1_copy_stmt_between.nl` から作る） |
| `tm.py` | 2つのコンパイラを交互に流し、CPU時間とメモリを比べる |
| `hand/` | 手書きの形。同じ所有者を両方の腕が渡す、片方の腕だけが渡す、腕の中で変える、など |
| `changed/` | 所有者を受けて、変えて返す形（`result.txt` は、main、候補の順に、検査とCの終了コード）と、部品を入れ違えた呼出し |
| `rewrite-set.txt` | Tの書換えの集合（`archive/cycle33-sets`）の結果 |
| `f2665.txt` | Fの負例の集合（`f2665/`）の結果 |
| `corpus-vs-aabdec00.txt`、`probes-vs-aabdec00.txt` | 既存の3,037本と、助言役とP・Fの試し293本の前後 |
