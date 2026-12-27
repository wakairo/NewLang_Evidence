# 第19回（独立R）の原本

- `JOBS.md`：仕事の説明40本（Pankを書く前に固定）
- `pos/`：正しい例40本。`drv/`：`export(c)` を使う物の C の試験プログラム。`expected_positive.tsv`：値と解放の回数の期待
- `neg/`：悪い例40本。`expected_negative.tsv`：誤りの行、操作、種類。`tools/make_neg.py` が `pos/` の写しに誤りを1つ入れる
- `rt/`：試験の共通部分と、確保と解放の回数を数える部分

読んだ物は issue #2589 と、commit 730126443b3adefc8c850441b50b9c38b2a742dc の仕様書2本だけ。
固定の前に、コンパイラもインタプリタも動かしていない。固定の前にかけた `tools/proofread.py` は、かっこの対応、`;` の抜け、名前の重なりだけを字面で見る読み合わせで、型、値、証明は見ない。
期待の値と解放の回数は手で求めた。ただし N11 の「どの入力で誤りが起きるか」だけは、同じ手順を Python で写して確かめた。
値の照合に使う `assert` は `main` と `check_…`、`fill_book` にある。それ以外の `assert` は、作者が前提を引き受けた物である。
仕様書はコメントの書き方を定めていないので、Pank の file にコメントは無い。

## 結果（固定の後に足した物。原本は commit 688659b のまま）

- 線の判定は、採用した main `64ecc5744908946d67ae45c8c00484465ae3bdd0` で見る（`results/main2`）。初稿のまま34/40、書き損じを直して34/40、大きい物1/6、誤受理0/40。線（36、4、0）に届かない。
- 試作 `138c6f5c` は `results/final`、候補1 `7b8cc925` は `results/cand1`、候補2 `b2d27d0b` は `results/cand2`、比べる main `73012644` は `results/base`。
- `results/PER_PROGRAM.md` が1本ごとの表。`result.json` に、診断の全文、時間、最大メモリ、組み立てと実行の結果がある。`negative.tsv` は悪い例の判定。
- 書き損じとして直した物は無い。
- 流し方：`python3 tools/measure.py NEWLANGC . OUT`、`python3 tools/judge.py OUT`、`python3 tools/report.py`。GCC 14.2.0 と Clang 18.1.3、それぞれ `-O2` と、ASan と UBSan をつけた `-O1` で動かした。
- `assert` は211個。値の照合が152個、作者が引き受けた前提が59個（25本）。`unchecked` は、S14 の `unchecked extern(c)` 1か所。
