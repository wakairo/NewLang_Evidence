# #2491 第12回：C から Pank を呼ぶ入口

- `spec.patch`：main `4be6b586` に当たる仕様（§31.1）と台帳（DI-051）のpatch。
- `ENTRY_FOR_R.md`：外部の独立R向けの文（`aa25f74d` で凍結）。その後の `spec.patch` の小さな直し3点（標準の型の名前、`char` の並びのキャスト、`write` の先の初期化）は入っていない。
- `ex.nl`、`shim.c`、`use.c`：文の表を手書きの入口で確かめたもの。`export(c)` はまだコンパイラに無い。
  `newlangc ex.nl > ex.c; sed 's/int main(/static int nl_unused_main(/' ex.c > lib.c`、`gcc-14 -std=gnu17 -O2 use.c shim.c`。`use.c` の期待値12組と停止10組が、gcc-14 -O2、gcc-14 ASan+UBSan、clang 18 -O2 で期待どおり。
- `nn.c`：引数に `[static N]` か `nonnull` を付けると、gcc-14 も clang 18 も `-O2` で `NULL` の確認を消す。
