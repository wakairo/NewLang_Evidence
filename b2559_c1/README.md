# C1：整理した picohttpparser（#2559、第16回、Track B）

元（C0）は h2o/picohttpparser の `066d2b1e9ab820703db0837a7255d92d30f0c9f5`。線は `TOPOLOGY.md` 第1版（T1）。外から見える宣言は同じ。

- `picohttpparser.c`、`picohttpparser.h`：C1。ライセンスは元のまま（MIT か Perl）
- `draft1.c`：初稿。最初に試験へ出した中身
- `NAMES.md`：名前の対応。`record/`：記録の表
- `run.sh`：上流の試験と、C0 との差の試験（`differ.c`）。gcc-14 と clang、符号なしの `char`、ASan と UBSan
- `faults.py`：C1 にわざと誤りを1つずつ入れて、試験が見つけるかを見る
- `speed.sh`、`speed.c`、`med.py`：速さ。`c0_rolled.c` は、C0 の8回の展開だけをやめた版（K8の行）

```
git clone https://github.com/h2o/picohttpparser C0 && git -C C0 checkout 066d2b1e && git -C C0 submodule update --init
./run.sh C0 picohttpparser.c /tmp/out 5000000
python3 -I faults.py C0 /tmp/out
awk '/^#define REQ/{p=1} p{print} p&&!/\\$/{exit}' C0/bench.c > req.h
./speed.sh C0 /tmp/out c0rolled=c0_rolled.c c1=picohttpparser.c > /tmp/speed.txt; python3 -I med.py /tmp/speed.txt
```

見ていない物：C0 より後の変更、P1、P2、`full-move/pico/`、#2559 のほかのコメント。ただし、書いた者（AI）が上流の後の版を学習で知っている可能性は消せない。
