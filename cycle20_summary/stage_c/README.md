# 要約で定義の合否を先に決める（#2596 段C、Track P、第20回、2026-12-28 JST）

パス（`/home/user/w/…`、`/tmp/…`）は作業環境の物なので、使う時に直す。

- `cmpl.py LIST OUT MAIN BIN...`：合否、診断、生成Cを main と比べる。公開26,354本の結果は `public.log`、違いは `public.out`。
- `wrapnl.py`：`newlangc` の代わりに置くと、全試験が渡すプログラムを `/tmp/rec` に集める（約2万本）。
- `orig.py PART PARTS BIN...`：渡す物の出所（ローカル、欄、配列の要素、HeapArray、直和の中身、引数など）と、関数の中の操作の総当たり（2,528本）。
- `mutantsc.py`、`told_mut.sh`：欠陥を1つずつ入れた32の版を作り、`tests/p2596/told.py` で見つかるかを調べる。結果は `mutants.txt`。
- `sumc.py`、`cmpk.py`：最初の試作の、理由ごとの数え上げと比較。
- `recursion_pointer.nl`：mainの再帰が通す、配列の要素から `ptr` を作る形。
- `new_loop_result.nl`：段Cで新しく通る定義の小さい例。
