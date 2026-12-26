# 整えた7関数の上流の変更（#2536 の1）

- `RULES.md`：選ぶ基準と測り方。差分を読む前に固定した（`19c7ed5c`）。
- `changes.py`：関数の中身が変わったcommitを出す。使った写しは、zlib `99623ef7`、sqlite `ae381e0e`（chromium.googlesource.com の写し）、curl `e31d22f8`（android.googlesource.com の `upstream-master`）。
- `diffs/`：その結果。`c43a` は、昔の名前 `Curl_multissl_version`。関数ができた時、名前だけの変更、注釈だけの変更（`new`、`gone`、`blank`）は数えない。
- `changes.tsv`：41件の表。`c43 b4bb9204` の「対象の誤り」は2つある。
- `nl/`：Pankに入る変更の、前と後の版。`same.sh` は、各版をその時のCと乱数で比べる。`copy_*.nl` は、今の整えた形ではCに残る写しをPankで書いた参考。
- `added.py`、`added.txt`：Cで足した行にある確認の数。c13は手で数えた。
- 判定は `4d83a10d`（main `926f45df` と `src/` が同じ）。
