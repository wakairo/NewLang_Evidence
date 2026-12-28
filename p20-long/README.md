# 1つの長い関数の検査（#2567、第20回、PR 2601）
結果は #2567 issuecomment-8136144269 とPRの本文。
- `ord.py`: 普通に書く形の長い関数3種を50〜500行で書き出す。`t.py`: 2つのコンパイラの時間と判定、`m.py`: 時間とメモリ。
- `rp2.py OLD NEW`: リポジトリの全 `.nl` で、終了の値、診断、出力を比べる。`pubn.py OLD NEW PART PARTS OUT`: 公開の23,641本。
- `san.py NEWLANGC`: サニタイザ版で全 `.nl` を流す。
- `crosscheck.diff`: 索引を引くたびに全部の行と突き合わせる専用の版への差分。結果を書き換える所を足したら、これで `rp2.py` を流す。
- 道具の中の `/tmp/p20`、`/home/user/w` は、作業した時の場所。

## PR 2604 の後の調べ（結果は #2567 issuecomment-8137994422、-8138776565）
- `lt.py NEWLANGC`: `tests/p2567/long.py` の形ごとの時間。サニタイザ版で遅い形を探す。`checks/ret2000.nl` は、出口を足すたびに全部を写していた例（ASanで265秒、直した後2秒）。
- `beh.py`: 枝や出口が100〜500個の関数を、Cにして動かす。`worst.py`: 上限の近くの一番重い形。`san2.py`: `san.py` に長い例を足した物。
- `checks/items-before.patch`: 500行のCの生成（26秒が2.2秒）。`checks/sum-64-trial.diff`: `sum` を64種類にする試作（出していない）。`sum-64.nl` と `sum-64-run.c` で動きを確かめる。
- `checks/wgo-60.nl`: `continue` が60個で、断るまで36秒かかる例（#2590）。
- メモリの内わけは、Track B の `b2567/memory/` の `memsite.c` と `sym.py` で見る。`-fno-omit-frame-pointer -O1 -g1` で組む。

## `sum` の上限を64へ（第21回の準備）

`sum64/`。`sum64-on-e952df73.patch` は main e952df73 への差の全部、`pr.md` はPRの説明の文。
`pairs.py NEWLANGC` は、32ビットの印で重なる種類の組（誤受理が出るか）、`calls.py 種類 呼出し h|p` は費用を測る例を作る、
`audit-diff.py 前 後` は `--audit-summaries` の出力を、印の幅を除いて比べる（中の作業ツリーの場所は直して使う）。
