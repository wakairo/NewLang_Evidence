# F #2480 — 候補1（リンクを数える）の反例探し

[NewLang_Compiler #2480](https://github.com/wakairo/NewLang_Compiler/issues/2480) のTrack F。基点は main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8` と、[Mの公開草案](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8021884545) 。
Mのメモと模型、Bの試作は読んでいない。**草案の規則を、F が独立に書いた小さな模型で試したもので、Pankのコンパイラの試験ではない。**

| ファイル | 内容 |
| --- | --- |
| `f2480_model.py` | 乱数でプログラム（順次、IF、loop、関数、貸出）を作り、所属の事実だけの検査器で受理したものを、番地を再利用するヒープで実行する |
| `named.py` / `named.txt` | 報告した反例の列。該当する規則を外すと受理されて壊れ、入れると拒否されるか正しく動く |
| `sweep.py` / `sweep.txt` | 走査しながら削除する形を、関数の要約ごとに受理するか |
| `wrap.py` / `wrap.txt` | 数を減らし忘れたとき、桁あふれで0に戻ること |
| `plain*.txt`、`precise*.txt` | 規則を全部入れた結果。各3万本×3 seed、違反0 |
| `off_*.txt` | 規則を1つずつ外した結果と、最小の反例 |

再現：`python3 f2480_model.py --programs 30000 --seed 1`（`--precise`、`--off kill_call` など）。1本のプログラムを、分岐と確保の失敗を変えて12回ずつ実行する。Python 3、追加の依存なし。

模型に無いもの：sum や配列の中のリンク、`ptr` をノードの普通のフィールドに置く形、再帰、入れ子の要約の再帰、排他refを引数に取る関数、`close`、同時実行。関数の集合は2つまで、リンクは1ノード2本。
