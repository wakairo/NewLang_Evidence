## R — 修復 head の最初の実値

新規固定 `repair-block-batch.pank`。通常 CHECK exit 0、named C17 emit exit 0、C17 3,722 bytes。原 C17 と独立 witness は GCC strict C17 の O0/O2 でそれぞれ build・実行とも exit 0。両 witness は emitted helper の商・余り・zero arm の実値と observer を次のように読んだ。

```text
block=5,3,0 observer=0 unit-entry=0
```

元 C17 を保全し、witness は同じ translation unit に include して既存 helper を呼んだ。生成 C の `/` と `%` は非ゼロの腕にだけあり、同じ通常 block の結果を除数に使う。C17 SHA-256 `a5b307c0464b62e4549fce77f1160e83a4269fe4ac54cfe880d2de1b745d08d0`。O0/O2 witness stdout SHA-256 `61b60bc3ea63006ca4ac94a14664677f9c82b5be87eea8edf7df81d5a1a94291`。この時点で Result MATCH、両負例、既存2対照は未実行。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703226736) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703238815)