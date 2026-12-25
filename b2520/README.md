# B #2520 の3 — 今の道具だけで、Cがする以上のことをしない形が書けるか

NewLang_Compiler main `4be6b5865c51e4da9712732defc1b66e1b08cb8e`、GCC 14.2.0、Clang 18.1.3、Intel Xeon 2.10GHz。コンパイラは変えていない。

```sh
mkdir nl && (cd nl && python3 ../cases.py)         # Pankの例を書き出す
sh accept.sh NEWLANGC nl                           # 受理と拒否 → out/accept.txt
python3 speed.py NEWLANGC nl CPU 31 OUT.tsv [例…]   # 速さ → out/speed-cpu1.tsv 、out/speed-cpu3.tsv
python3 small.py NEWLANGC nl                       # 1行の関数の機械語、約束が破れた時 → out/small.txt
```

- 比べる版は全部別の翻訳単位に置き、1回ずつ交互に31回測る。`-O3` 。比は中央値、幅は95%。全部の版で計算結果が同じことも確かめる。
- 「もしも」の版は、生成されたCを文字の置換で書き直したもの。コンパイラの変更ではない。
- 確保の例は、C版も `malloc` と `free` を `volatile` の関数ポインタで呼ぶ（生成Cと同じ）。直接呼ぶと、GCCとClangは使われない確保や書込みを消し、比べられない。
- 機械の揺れは、同じ版でも回によって1割ほどある。
