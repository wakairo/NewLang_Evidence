# 演算子の順、`!`、`assert` の中の計算（NewLang_Compiler #2560、Track P）

実装は Compiler の branch `claude/project-thread-e26tky` 。場所（`base/newlangc` など）は道具の中にあり、使う時に直す。

- `opsame.py`：既存の全 `.nl` の合否、最初の診断、生成Cを main と比べ、違う物を全部出す。
- `opmeaning.py N`：要る所にだけ `{ }` を書いた乱数の式。合否は全部囲んだ形と、値はCの式と比べる。
- `opassert.py N`：`assert(E); X`、`if (E) {X}`、`if (!{E})` が X に同じ事実を渡すか。`assert(E)` の中の前提が `let r = E` と同じか。
- `opreplay.py COMPILER`：試験Aの記録で、まだ断る行を、前の回に知らせていたか。言語が広がって断らなくなった行を分ける（`v2585/replay.py` はそれを「知らせなかった」と数える）。
