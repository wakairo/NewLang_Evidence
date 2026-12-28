# 要約で定義の合否を先に決める（#2596 段C、Track P、第20回、2026-12-28 JST）

パス（`/home/user/w/…`、`/tmp/…`）は作業環境の物なので、使う時に直す。

- `cmpl.py LIST OUT MAIN BIN...`：合否、診断、生成Cを main と比べる。公開26,354本の結果は `public.log`、違いは `public.out`。
- `wrapnl.py`：`newlangc` の代わりに置くと、全試験が渡すプログラムを `/tmp/rec` に集める（約2万本）。
- `orig.py PART PARTS BIN...`：渡す物の出所（ローカル、欄、配列の要素、HeapArray、直和の中身、引数など）と、関数の中の操作の総当たり（2,528本）。
- `mutantsc.py`、`told_mut.sh`：欠陥を1つずつ入れた32の版を作り、`tests/p2596/told.py` で見つかるかを調べる。結果は `mutants.txt`。
- `sumc.py`、`cmpk.py`：最初の試作の、理由ごとの数え上げと比較。
- `recursion_pointer.nl`：mainの再帰が通す、配列の要素から `ptr` を作る形。
- `new_loop_result.nl`：段Cで新しく通る定義の小さい例。

## 後半（main `b82b021c` と合わせた `aa36b054` まで）

結果の本文は #2596 issuecomment-8144555191。

- `mutantsc.py [番号]`：最後の2つは、断った結果の使い回しの欠陥。`mutants_6524ce67.txt` はその版の結果（28は、この時に組み立て直せず、結果が無い）。
- `times.py LIST OUT`：1本ごとのCPU時間とメモリを、main と段Cで測る。
- `decided_7b9e9149.patch` と `decided.py LIST`：本体を開かずに決まった定義と、要約で進んだ呼出しを数える。今の作りでは、試した結果を捨てたプログラムを別に数える必要がある（`decided.py` は11番目の数で見る）。
- `not_found.py`、`not_found_cases.py`：来ない所の原因の条件が見つからない形（#2611）を数える。
- 落とし穴：重い機械で同時に走らせると、時間の上限の注（`the search for more refusals stopped`）だけが違って出る。

## `steps.py`（`85f344d7` で足した物）

`python3 steps.py 500 u > a.nl` は、`if` で分かれる計算を500段並べた関数を作る。長い関数の時間を測る例。
main `8df83439` 0.51秒、`0e653b59` 1.09秒、`85f344d7` 0.27秒（普通の組み立て、CPU）。
原因と直しは #2596 issuecomment-8148990750。
