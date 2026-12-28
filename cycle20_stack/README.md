# スタックの枯渇の確かめ（第20回、Track M、#2557）

main `64ecc574`、x86-64 Linux、GCC 14.2 と Clang 18.1。結果は NewLang_Compiler の `docs/NewLang_Stack_Safety.md` の3節。

```
newlangc --emit-c-library big big_frame.nl
gcc-14 -O0 -fno-stack-clash-protection -pthread big.c guard_probe.c -o h && ./h 16384 && ./h 65536
newlangc --emit-c-library r deep.nl
gcc-14 -O0 -DNEWLANG_RECURSION_STACK=67108864 r.c deep_main.c -o r && ./r
```

`guard_probe.c` は、スタック、ガードページ1つ、その先の印を付けた領域を並べ、止まった時に印が何バイト変わったかを数える。引数はスタックの大きさ。
