# 検査を通ったのにCにならない原因を直した時の道具（#2543、第15回、2026-12-26）

候補は Compiler の PR 2553（`603628dd`、基点 `3ec29202`）。結果は #2543 issuecomment-8093567140。道の名前（`/home/user/w/…`）は作業した時の物なので、読み替える。

- `sweep.py OLD NEW` ：全 `.nl` のCHECKとCの判定、生成Cの違いを、2つのコンパイラで比べる。
- `emitfail.py COMPILER...` ：CHECKは通りCにならない物を数える。2つ渡すと、増えた物と減った物を出す。
- `assume.py OLD NEW` ：`--contracts=assume` の時の判定の違い。
- `newly-emitted.txt` と `native.sh` ：新しくCになった74本を、GCCとClang（ASan・UBSan）で動かす。`zero-step` の3本は終わらない。
- `full.sh N` ：作業中の木の写しで全CTestを流す。`fails.py DIR` は、落ちた試験の最後の行だけを並べる（DIRは `Testing/Temporary`）。
- 31本の測り直しは `../p2476_cycle14/conv.py`。
