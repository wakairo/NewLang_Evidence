# 値の欄の補助関数で、届く数がどう増えるか（#2531）

コンパイラは試作 `a3e7f9f0`（Fの審査前）。

- `swap.tsv`：40関数を、実際のCの中で1つだけ差し替えられるか。
- `gen.py`：欄の一覧（`*.fields`）から、Cの補助関数とPankの宣言を作る、見積もり用の試し。仕様の案ではない。
- `zlib.sh`：zlib 1.3.2 の `bi_flush`（z39）と `gz_load`（z24）を差し替え、`make teststatic` と、圧縮した中身の一致を見る。
- `mini.c`：`sqlite3WalWriteLock`（s48）と `Curl_pgrsSendPause`（c19）。`struct` と呼び先は小さな代役で、上流の試験ではない。
