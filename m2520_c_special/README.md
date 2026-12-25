# #2520：Cの特殊な部分

- `count.py`、`count.txt`：#2478 と同じ関数200（curl 8.24.0、SQLite 3.55.0、zlib 1.3.2、musl 1.2.6。配布物のSHA-256は一致）を、綴りで数えたもの。macroは展開しない。定義そのものや添字を拾う誤りが数件ある（手で見て、確保・配列・ビット演算の数から引いた）。`functions.tsv` と `ids40` は #2478 の抽出の写し。
- `probes/`、`probes.txt`：main `4be6b586`、frontendだけのbuild、`--check`。
- `bench/`：`gcc-14`（14.2.0）と clang 18.1.3 の `-O3 -std=gnu17`、Xeon 2.30GHz の1台、41回の最良。`b.c` は確保を含む、`d.c` は確保済みへの書込み、`pad.c` は生成された命令を見るもの。Pankのコンパイラの出力ではなく、生成Cに相当する手書きのC。
