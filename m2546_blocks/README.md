# #2546 (3)：ブロック式で優先順位を示せるか

main 3ec29202（frontend だけ、GCC 14.2 で build）。受理した物は GCC 14 と Clang 18 で C を組み立てて動かした。

- `examples/`：左右の入れ子、評価の順、借用、引数、条件、`assert` の中。`paren*`、`left3`、`right3` は断られる形。
- `eq.py`：`{ a + b } * c` と `let t = a + b; t * c` の判定を比べる（618組）。先頭の `N` と `D` を書き換えて動かす。
- `examples/if_plus.nl`：検査は通り、Cにならない（`V1-BACKEND-UNSUPPORTED`）。`if_plus2.nl` のように、もう一重の `{ }` で包むと動く。
