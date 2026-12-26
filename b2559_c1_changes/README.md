# C1 に、上流の後の8件の変更を当てた記録（#2559、第16回、Track B）

- `picohttpparser.c`、`.h`：8件を当てた後の C1。`diff/N.diff`：変更ごとの差分（前の版との差）
- `changes.tsv`：変更ごとの記録。`CONTRACT_DIFF.md`：契約の差
- `try.sh DIR TESTREV [回数] [種]`：合格の印。上流のその時の試験、`four.c`（C0 に同じ変更を当てた物との差）、`long.c`（長い本文。変更2から）
- `next.sh`：次の変更へ進む（C0 には上流の差分をそのまま当てる）。`mut.sh`：わざと誤りを1つ入れて、どの試験が見つけるかを見る。`cut.c`：切り方で答えが変わる例

始めの版は Evidence `cc8bfbd7f` の `v2559/move/versions/`。上流は `dd573d8` まで。当てた順は d236094、3665241、a875a01、320723f、7ca8000、33709b2、da40613、679f0f9。全部当てた C0 は、上流の `dd573d8` と1字も違わない。

置き場所：`try.sh` の隣に `picotest/`（h2o/picotest の 70b9797 の `picotest.c`、`.h`）、上に `up/`（上流の clone）と `v2559/`。`UP` と `FOUR` で変えられる。
