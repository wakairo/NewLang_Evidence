#!/usr/bin/env python3
"""段数Nの入力を作る。形は NewLang_Evidence archive/cycle3-review-7e5c57c/perf と同じ。
使い方: gen_chain.py {copy|ari|if} N > out.nl"""
import sys
k, n = sys.argv[1], int(sys.argv[2])
print("fn f(x: u8, c: bool) -> u8 {\nlet v0 = if (x < u8(9)) { x } else { u8(3) };")
for i in range(1, n):
    print({"copy": f"let v{i} = v{i-1};", "ari": f"let v{i} = v{i-1} % u8(9);",
           "if": f"let v{i} = if (c) {{ v{i-1} }} else {{ u8(3) }};"}[k])
print(f"v{n-1}" if k == "ari" else f"let z = v{n-1} + u8(1); z")
print("}\nfn main() -> unit { unit }")
