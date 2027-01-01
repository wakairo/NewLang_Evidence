# 本体を開く理由（第33回、#2596、Track P）

- `definitions.py NEWLANGC 木の根 入力の一覧`：`--audit-summaries` の `definition` の行を数える。入力は main `a674fc06` の `tests`、`examples`、`benchmarks` の `.nl` 3,037本。
- `definitions-after.txt`：その結果。受理1,652本で、理由の無い定義は0。
- `ordinary-only.patch`：古い専用の読み方（1回目）を飛ばし、一般の読み方だけにする試し。mainには入れない。
- `definitions-ordinary-only.txt`：その版の理由の数。本体を開いた定義は304から104になる。
- `ordinary-only-no-c.txt`：その版で `--check` は通り、Cの生成だけが断られる、リポジトリの .nl 23本（全3,055本のうち）。逆向きの差は0。診断の番号か文だけの差は28本。
- `choose-struct.patch`：`choose` の要約（structの形）。PR 2674 としてmainに入った（`a1e8538c`）。元は PR 2673 の `a44759d1` の上の差分。結果の整数と配列の長さが、どの引数の物の写しかを、要約に載せる。
- `choose-sum.patch`：同じ印を、`sum` の中身にも付ける。上の次に当てる。
- `rotate_full.py`：#2670 の入替えの試験の、全部の組合せ（558本）。コンパイラの `tests/p2670/rotate.py` は、この中から選んだ208本。
- `one_of_run.py NEWLANGC 本数 [種]`：その印を、生成したCを動かした答えと比べる（`ofuzz.py` が乱数のプログラムを作る。同じ所に置く）。答えの使い回しで印を消さないように壊した版は、1,500本で49本が見つかる。
- `decided.py`：Tの `choose.py` の正しい物のうち、全部の定義が本体なしで決まった数。種1の1,082本で、PR 2674 の前は0本、後は631本。
