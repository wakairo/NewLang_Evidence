# Pank and C, both directions, by hand (#2491, 2026-12-25)

Compiler: NewLang_Compiler main 5c5ecc33 with p2492/span-param/span.patch (Evidence 371a8553). gcc-14.

- `libm.c` is the compiler's output for `../m2491_span_param/find.nl`. `shim.c` is a hand-written exported entry around it.
  `gcc-14 -std=c17 -O2 -c shim.c cfind.c && gcc-14 -std=gnu17 -O2 use.c shim.o cfind.o -o use && ./use`
- `imp2.c` is the output for `imp.nl` with one function body replaced by a `memchr` call. It exits 0; the original aborts on its assertion.
- `al*.nl` read a stale value through overlapping arguments of an uncalled function and are rejected; `ok*.nl` are the correct twins and are accepted.
