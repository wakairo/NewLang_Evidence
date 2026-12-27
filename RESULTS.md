# 第19回（独立R）の結果

- 線の判定は、採用した main `64ecc5744908946d67ae45c8c00484465ae3bdd0` で見る（`results/main2`）。初稿のまま34/40、書き損じを直して34/40、大きい物1/6、誤受理0/40。線（36、4、0）に届かない。
- 試作 `138c6f5c` は `results/final`、候補1 `7b8cc925` は `results/cand1`、候補2 `b2d27d0b` は `results/cand2`、比べる main `73012644` は `results/base`。
- `results/PER_PROGRAM.md` が1本ごとの表。`result.json` に、診断の全文、時間、最大メモリ、組み立てと実行の結果がある。`negative.tsv` は悪い例の判定。
- 原本は commit 688659b のまま（`sha256sum -c SHA256SUMS` で確かめられる）。
- 再帰を使う正しい例は9本（L02、L04、L05、S06、S07、S17、S19、S22、S33）。`JOBS.md` の一覧には L04 が抜けている。
- 書き損じとして直した物は無い。
- 流し方：`python3 tools/measure.py NEWLANGC . OUT`、`python3 tools/judge.py OUT`、`python3 tools/report.py`。GCC 14.2.0 と Clang 18.1.3、それぞれ `-O2` と、ASan と UBSan をつけた `-O1` で動かした。
- `assert` は211個。値の照合が152個、作者が引き受けた前提が59個（25本）。`unchecked` は、S14 の `unchecked extern(c)` 1か所。
