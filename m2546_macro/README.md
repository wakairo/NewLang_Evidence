# #2546 (4)：1バイトの引数を直接読むCのマクロ

`newlangc --emit-c-library out X.nl --c-header h.h`（`arr.nl` は `h2.h`）の後、`cc -std=c17 -I. -c out_extern.c`。GCC 14.2 と Clang 18 で同じ結果。

- 止まる：`first_m`、`idx_m`、`byte`、`i8`、`m8`、`arr`
- 通る：`first_f`、`first_w`（普通の関数で包む）、`first_cast_m`（マクロの中でキャスト）、`first_as_arg_m`（引数を関数に渡すだけ）、`wide_m`（4バイト）、`bool`

手引きの文は `migration.patch`（`docs/NewLang_C_Migration.md`、main 3ec29202）。
