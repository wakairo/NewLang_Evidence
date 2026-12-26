# PankからCを呼ぶ最小案の点検（Compiler #2531。未採用）

- `spec.patch`：main `fb4fdf46` に当てる §31.2 の下書きと、§31.1 の直し。2026-12-26 に、同じ番地の確認とCの側の綴りを入れた。コンパイラは変えていない。
- `hole.c`：手書きのC。宣言の照合は通るのに、約束が無いと壊れる4つ。gcc-14 `-fsanitize=address` で a、b、c は解放後の使用、d は `read` の範囲の値が変わる（r=0）。引数に a〜d を渡す。
- `decl_check/`：宣言とヘッダの照合21通り。`sh decl_check.sh`（gcc-14 14.2、clang 18.1）。`result.txt` が結果。`f()` の宣言は、足して clang の `-Wdeprecated-non-prototype`、GCC の `-Wstrict-prototypes`（ヘッダ全体に効く）で止まる。
- `fill_base.patch`：main に当てる、`spec.patch` と `HeapPrefix`（`../m2520_heap_prefix/spec.patch`、fb4fdf46 へ合わせ直し）をまとめたもの。`fill.patch` はその上に当てる、借りて先頭から書く `Prefix<T>` と `counts`。
- `fill.c`：`counts` の規則（0以上かつ残り以下の時だけ増やす）を、libcの関数で動かしたもの。最後の1つは、バイト数を返す関数を `u32` で宣言した誤りで、見つけられないことを示す。
- `first.py`：大きさの分からないCの型を先頭の1バイトとして比べる規則の総当たり。重ならないのに止める組は0。
