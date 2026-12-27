# 1ソースの構文数の上限（#2567 の（ア））

- `limits.patch`: 上限を上げるcommit（ `git am` 用）。PR 2566 の `3a81021b` の上に当たる。
- `examples/`: 約1,000行の例。どれもTの固定の例ではない。
  - `pico-twice.nl`（843行）: 移植版P1を2つ並べた物。 `main` が無い（ `--check` と `--emit-c-library` で使う）。
  - `pico-inflate-adler.nl`（1,007行）: 移植版P1、`tests/p2507/inflate_dictionary.nl`、`tests/p2492/adler32.nl` 。
  - `six-programs.nl`（1,250行）: `tests/` の別々の6つ。 `main` から6つの `main` を呼ぶ。
- `tools/`: `me.py`（時間、メモリ、診断）、`scale.py`（大きさを変えて測る。P1の写し `p1.nl` が同じ場所に要る）、`merge.py`（別々のプログラムを1つにまとめる）、`long.py`（長い入力の30種類。1つは遅いので外した）、`emit.py`、`count-work-and-tables.patch`（構文数、本体と枝の検査の回数、表ごとの最大を出す計測用の差分。 `c134aa3` の上に当たる。 `NODES=1` で出る）、`bodies.py FILE.nl`（呼出しを数えて、入口ごとの本体の検査の回数を出す）。作業場所のパスは書いたまま。

結果は https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8110708325 。移植版のもとは branch `claude/project-thread-oti3a0` の `full-move/pico/p1.nl` 。
