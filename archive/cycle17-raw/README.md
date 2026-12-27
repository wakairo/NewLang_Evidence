# 生のバイトの操作の試験（第17回、T、#2576）
- `rows.py NEWLANGC`: 表の10行。正しい例15本（値まで確かめる）と誤った例41本。677b374c 以後、`a == b` の後の読み1本だけが、正しいのに断られる。
- `rawrand.py NEWLANGC 本数 種`: 乱数。模型が `Storage` を1バイトずつ持ち、全部の入力で実行する。`rr-*.txt` が結果（11〜13は 677b374c、61は 903ce6e5、62は 5c43733c）。
- `red.py NEWLANGC internal|called|calledint 種 本数`: 内部エラーや、呼ぶ時だけ断られる物を小さくする。
- `internal.nl`、`internal-call.nl`、`join.nl`: 677b374c で見つけた形。903ce6e5 で直った。
