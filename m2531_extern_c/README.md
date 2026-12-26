# PankからCを呼ぶ最小案の点検（Compiler #2531。未採用）

- `spec.patch`：main `fb4fdf46` に当てる §31.2 の下書きと、§31.1 の直し。コンパイラは変えていない。
- `hole.c`：手書きのC。宣言の照合は通るのに、約束が無いと壊れる4つ。gcc-14 `-fsanitize=address` で a、b、c は解放後の使用、d は `read` の範囲の値が変わる（r=0）。引数に a〜d を渡す。
- `decl_check/`：宣言とヘッダの照合21通り。`sh decl_check.sh`（gcc-14 14.2、clang 18.1）。`result.txt` が結果。`f()` の宣言は、足して clang の `-Wdeprecated-non-prototype`、GCC の `-Wstrict-prototypes`（ヘッダ全体に効く）で止まる。
