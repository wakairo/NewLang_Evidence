# CからPankを呼ぶ入口（#2514、PR 2521）の試験の道具

Track P、2026-12-25。コンパイラは PR 2521 の `f430fad4`（`unused*.py` は `f78eeef2`）、比べる元は main `4be6b586`。

- `entryfuzz.py COMPILER SEED COUNT [CC FLAGS...]`: 宣言（引数11種×型15種、1〜5個）と呼出しを乱数で作る。答えは、この中の評価器が仕様だけから決める（破った確認の番号、または結果と書いた全バイト）。
- `exportsweep.py COMPILER TREE [HOST]`: 既存の `.nl` のうち、Cへ出せる関数を全部 `export(c)` にして、ライブラリにし、Cコンパイラにかける。
- `oom.py`: コンパイラの確保を1か所ずつ失敗させる（`../p2507/oom_preload.c` を使う）。残るファイルが無いか、正しいかを見る。
- `unused.py COMPILER [OTHER]`: 使われない関数の引数の型120種 × 使われるコード8種（`main` つきと、`main` の無いライブラリ）で、CHECKが通ればCがコンパイルできるかを見る。`unused_pairs.py` は、使われない関数が2つの組を乱数で選ぶ。
- `pairsweep.py A B TREE`: 既存の `.nl` を2つのコンパイラで比べる（終了コード、生成C、診断。絶対パスで渡す）。
- `mklib.sh COMPILER SRC OUT.c OUT.h [FAULT]`: 境目の確認を1つ外したライブラリを作る。`fakecc` は同じことを、PRの試験（`tests/p2514/run.py`）に渡せる形にしたもの。`faults.sh` が両方の試験を12の版で流す。
- `swap/`: 差し替えた10件（core-swap `e4dc1dd9`）。`make.py` が元の核から `export(c)` の版を作る。`same.c` は、上流の試験に通った手書きの境目と、生成した境目を、同じ乱数の入力で比べる。上流のプログラムに入れて試験を流すことはしていない。
- `cost/`: 引数4つ（ポインタ4つ）の小さい関数を、別の翻訳単位から呼ぶ時間。

作業環境の場所（`/home/user/w`）が書き込まれているものがある。
