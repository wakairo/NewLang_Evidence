import sys; sys.path.insert(0,"/tmp/w13b/tests/p2525"); 
S="nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize"
for N in (6,9,12,15,18,24):
    b=("".join(f"let z{i} = n % usize({i + 2}); if (z{i} <= len(t)) {{ unit }} else {{ return usize(0); }}; " for i in range(N)) +
        "let m = loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == u8(0)) { break i; } "
        "else { continue(i + usize(1)); } } else { break i; } }; loop (j = m) { if (usize(0) < j) { "
        "if (j < n) { continue(j + usize(1)); } else { unit }; let d = j - usize(1); let e = read(element(s, d)); "
        "continue(d); } else { break m; } }")
    open(f"m{N:02}.nl","w").write(f"export(c) fn f({S}) -> usize {{ {b} }}\n")
    b2=b.replace("if (j < n) { continue(j + usize(1)); }","if (j < n) { if (j < len(s)) { continue(j + usize(1)); } else { return j; } }")
    open(f"k{N:02}.nl","w").write(f"export(c) fn f({S}) -> usize {{ {b2} }}\n")
