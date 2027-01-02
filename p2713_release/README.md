# 0.7.2 の候補（誤受理 #2713 の直しだけ、Track P、2027-01-03 JST）

**独立Rは、ここを読まないでください。** 公開するかはオーナーが決めます。mainの枝には押していません。

- `r072.bundle`：0.7.1（`5b1a13b0`）の上の1 commit、枝 `r072`、`1cff07a4fa14c47edc10e59ad358f5930f0e01f7`。`5b1a13b0` を持つ写しの中で `git fetch r072.bundle r072`。`r072.patch` は同じ物。
- 中身：`src/integer_guard.c`（mainの `e440e65a` と同じ差）、`tests/p2713/run.py`、`CMakeLists.txt` の登録。
- 結果は #2713 の投稿にある。
- `lost.py`、`classify_lost.py`：直した版が失う正しい物を数え、偽の関係で通っていた物かを分ける道具。Fの `f2665/boolloop36.py`（`3394e775a`）を使う。パスは作業環境の物。
