# Cの入口で、数だけの欄の struct とその範囲を受ける文案（Compiler #2546）

文案は `SPEC.md`（未採用）。下は手書きのCとPankで、入口の実装ではない。GCC 14.2 と Clang 18。

- `gen.py` → `gen.txt`：`h.h` の型と、宣言の照合。照合は、欄を1で並べた初期化に `missing-braces` と `missing-field-initializers`、`T` の配列に `pedantic` をerrorで使う（Track F の方法）。両方のコンパイラを通り抜けるのは、番地を数で持つ欄だけ。
- `use.c`、`g_check.h`、`j.h`：照合をヘッダに置くと、使う側が `-DPARENT` で読んだ時に、使う側のコンパイルが止まる。
- `overlap_u64.nl`、`overlap_u64.c`：今の入口に、要素の途中で重なる範囲を渡す例。`u16`、`u32`、`u64` で同じことを試し、どれも確認5（alignment）で止まった。`contracts` の check と assume、GCC と Clang で同じ。
- `alias.c`：並びが同じ別の `struct` として書くと、`-O2` で答えが変わる（1と2）。`may_alias` か、欄を数として読み書きする形なら変わらない。
- `mis.c`：要素の途中で重なる2つの範囲では、欄ごとの事実が壊れる。番地の差の確認で見つかる。
- `twice.c`：番地を数の欄に持つ型を写すと、二重に解放する。
- `probes/`：`struct` の要素。main 3ec29202 で、要素全体の読み書きは通る。要素の `ref` に `@` を使う形は `P7-SINGULAR-REF-PRECISION` で断られる。
