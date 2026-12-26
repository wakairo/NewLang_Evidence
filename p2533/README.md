# 失敗した後の持ち主を直和と Option で運ぶ（#2533、第14回、Track P）

候補は NewLang_Compiler の `e653ed9c`、土台は main `926f45df`。

- `forms.py`：4つの契約の書き方480通りと、手で書いた「確保と解放の順番」。
- `table.py COMPILER --run`：各通りの CHECK、`main` を空にした CHECK、C、ASanつきの実行（確保の失敗を1つずつ入れる）。結果は `table-main.txt`、`table-candidate.txt`、1通りずつは `cells-*.tsv`。
- `bad.py COMPILER`：責務を1つ壊した2,784本（`main` を空にした版も）。結果は `bad-candidate.txt`。
- `deferred.py COMPILER...`：§26.26a が選ばない位置。`*` は `main` を空にした版。結果は `places.txt`（0=main、1=候補）。
- `fuzz.py COMPILER SEED COUNT [--break] [--asan]`：乱数の本体を、実行器と比べる。値、確保と解放の順番、確保の失敗を1つずつ。`--break` は、実際に通る経路が誤りになるまで責務か添字を1つ壊す（作れない種は `skip`）。`show.py` は種の本文と診断を出す。
- `cost.py COMPILER...`：持ち主を運ぶ直和を1、2、4、8個並べた時の検査の時間。結果は `cost.txt`。
- `mutants.py`：守りを1つ外した版で試験が落ちるか。`nested` と `result` は先に流し、どちらも `p2533/run.py places` が落ちた。残りは `mutants.txt`。

落とし穴：`INTEGER-ARITHMETIC-PRECISION` と `P2-NODE-LIMIT` の拒否は、生成器の足し算と本体の大きさによる。持ち主とは関係ない。
