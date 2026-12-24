# V #2480

実行時の入力で伸び縮みするリストの、試料と物差し。入口は [CONTRACT.md](CONTRACT.md)。

- `c/`：C版（`app.c` が基本、`app2.c` が拡張）。`changes/`：変更3種を加えたC版
- `cases-*.jsonl`：入力、失敗させる確保、期待する出力と確保・解放の順
- [HIDDEN.md](HIDDEN.md)、`c-hidden/`：中身を隠したC版（参考の列）。`python3 -I tools/hidden.py . c-hidden-static.tsv`
- `c-baseline.tsv`：C版と壊れた変種の実測
- [PROTOTYPE.md](PROTOTYPE.md)、`pank/`：Bの試作の公式な分類と費用

- [UNCOUNTED.md](UNCOUNTED.md)：数えない版（直接書く形と `join` の形）の固定、結果。`B2480` は Evidence `c89eee13` の `b2480/`

```
python3 -B pank/uncounted_run.py B2480 . good [join]
python3 -B pank/uncounted_run.py B2480 . faults OUT.tsv [join]    # 約70秒
python3 -B pank/change3_run.py B2480 . pank/change3.tsv
CPU=1 python3 -B pank/cost.py B2480 . 1000000 OUT.tsv uncounted   # 約90秒。ほかの作業と並べない
```

```
python3 -I tools/model.py .
python3 -I tools/make_changes.py c changes
mkdir /tmp/g; python3 -I tools/faults.py c /tmp/g
python3 -I tools/check.py . /tmp/g c-baseline.tsv     # 約40秒
```
