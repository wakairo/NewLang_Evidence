# Track F の引き継ぎの部品

入口は branch `track-f-memo` の `TRACK_F_MEMO.md`。

- `setup.sh`：道具が待っている置き場所（`/tmp/pool`、`/tmp/trk`、`/tmp/w`、`/tmp/c`）を、空の環境に作る。`gcc-14`、`cmake`、`ninja`、`xz` が要る
- `public-corpus.tar.xz`：公開の集合 20,389本。`trk/` はコンパイラのリポジトリの `.nl`（2026-12-26 時点の 2,821本）、`pool/` はGitの履歴の `.nl` と、このフォルダの上の `f2*` の乱数の道具が作った物（17,568本、中身の違う物は 8,772本）。集めた時の手順は残っていないので、作り直さず、これを使う
- `helpers/asan.py newlangc`：`trk` の全件を、ASanつきで組んだコンパイラに通す
- `helpers/meas.py 名=newlangc …`：`helpers/goal/` の重い8本（公開ずみのRとTの題材）の、検査の時間とメモリ
