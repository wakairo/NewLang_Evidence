# F #2480 — 規則の第2版の照合

対象は [Mの第2版](https://github.com/wakairo/NewLang_Compiler/issues/2480#issuecomment-8023048808) 。上の階層の模型に、解放の結果を束縛して後で分岐する形、`loop` が触れない `ptr`、集合が違えばノードも違うという規則（`--sets-apart`）を足した。Pankのコンパイラの試験ではない。

- `model_v2.py`：模型。`named_v2.py` / `named_v2.txt`：報告した列。
- `v2_*.txt`：直した規則で、各2万5千本×2 seed、違反0。`v2_apart_*.txt`：`--sets-apart` を加えた同じ条件。
- `off_*.txt`：規則を1つずつ外した結果。
- 再現：`python3 model_v2.py --precise --programs 25000 --seed 1`（`--sets-apart`、`--off pend_kill` など）。

`named_v2.txt` の「8 … release in a function」は、集合ごとの要約を持たない模型の結果。第2版の文面では、この形は受理される。
模型に無いもの：再帰、sumや配列の中のリンク、`close`、排他の `ref` を引数に取る形そのもの（集合を渡す関数と同じ効果として扱う）、型の性質 `Replaceable`。
