## R — 追補の最初の不成立

固定第6入力 `repair-order-width.pank`。通常 `--check` は `2026-12-14T15:02:16Z` に exit 3、stdout 0 bytes。stderr 128 bytes の原文。

```text
inputs/repair-order-width.pank:4:33-4:34: error(precision)[USIZE-DIVISION-NONZERO]: the evaluated divisor needs a nonzero proof
```

stderr SHA-256 `58997fcbff39c26358232ec55a01d06139bff670e6797966c78b99d40818e700`。fixed oracle では `usize(0) < width` の true edge が同じ Copy 除数の非ゼロを証明する。実測は比較の前で停止せず、商の `/` 位置でその証明を満たせず安全に拒否。余り、C17、strict C17、native 実値は未実行。既存 R03 の代わりに走らせた第6入力であり、これ以上の入力は実行しない。 [追補 source と oracle](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703365219)