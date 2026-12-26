S="nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize"
def w(n,b): open(n+".nl","w").write(f"export(c) fn f({S}) -> usize {{\n{b}\n}}\n")
G="if (n > len(s)) { return usize(99); } else { unit };\n"
# circular: each relation justified by another, none inductive
w("bad_circ",G+"loop (i=usize(0), a=n, b=usize(0)) { let q = len(s)-a; if (i<usize(3)) { continue(i+usize(1), b, a+usize(1)); } else { break q; } }".replace("a+usize(1)","if (a < usize(1000)) { a + usize(1) } else { a }"))
w("bad_circ3",G+"loop (i=usize(0), a=n, b=usize(0), c=len(t)) { let q = len(s)-a; if (i<usize(3)) { continue(i+usize(1), b, c, a); } else { break q; } }")
w("ok_circ3",G+"loop (i=usize(0), a=n, b=usize(0), c=n) { let q = len(s)-a; if (i<usize(3)) { continue(i+usize(1), b, c, a); } else { break q; } }")
w("bad_two_cont",G+"loop (i=usize(0), a=n, b=usize(0)) { let q = len(s)-a; if (i<usize(3)) { if (i == usize(1)) { continue(i+usize(1), len(t), a); } else { continue(i+usize(1), b, a); } } else { break q; } }")
w("bad_first_only",G+"loop (i=usize(0), a=n, b=len(t)) { let q = len(s)-a; if (i<usize(1)) { continue(i+usize(1), b, a); } else { break q; } }")
# late values
w("bad_late1","let k = loop (i=usize(0)) { if (i == n) { break i; } else { unit }; if (i >= len(s)) { return usize(0); } else { unit }; continue(i+usize(1)); }; usize(read(element(s,k)))".replace("usize(read(element(s,k)))","let e = read(element(s,k)); usize(e)"))
w("bad_late2","let k = loop (i=usize(0)) { if (len(t) == usize(0)) { break n; } else { unit }; let l = if (n < len(s)) { n } else { return usize(0); }; break l; }; let e = read(element(s,k)); usize(e)")
w("ok_late2","let k = loop (i=usize(0)) { if (len(t) == usize(0)) { return n; } else { unit }; let l = if (n < len(s)) { n } else { return usize(0); }; break l; }; let e = read(element(s,k)); usize(e)")
w("bad_late3","let k = loop (i=usize(0)) { if (i == usize(3)) { break n; } else { unit }; let r = n % usize(4); if (r < len(s)) { continue(i+usize(1)); } else { return usize(0); }; }; let e = read(element(s, n % usize(4))); usize(e)")
w("bad_infeasible",G+"let k = loop (i=usize(0)) { if (i > n) { break len(s); } else { unit }; if (i < n) { continue(i + usize(2)); } else { break usize(0); }; }; let e = read(element(s,k)); usize(e)")
w("ok_infeasible",G+"if (len(s)==usize(0)) { return usize(0); } else { unit }; let k = loop (i=usize(0)) { if (i > n) { break len(s); } else { unit }; if (i < n) { continue(i + usize(1)); } else { break usize(0); }; }; let e = read(element(s,k)); usize(e)")
# arms
w("bad_arm1","let k = if (n < len(s)) { n } else { len(t) }; let e = read(element(s,k)); usize(e)")
w("bad_arm2","let k = if (n < len(s)) { n } else { if (len(t) < len(s)) { len(t) } else { len(t) } }; let e = read(element(s,k)); usize(e)")
w("bad_arm3","if (len(s)==usize(0)) { return usize(0); } else { unit }; let k = if (n <= len(s)) { n } else { usize(0) }; let e = read(element(s,k)); usize(e)")
# product
w("bad_prod","if (len(s) > usize(1000)) { return usize(0); } else { unit }; if (n < len(s)) { let j = n * usize(2); if (j <= len(s)) { let e = read(element(s,j)); usize(e) } else { usize(1) } } else { usize(0) }")
w("bad_prod2","if (n < len(s)) { let j = n * usize(2); j } else { usize(0) }")
w("bad_wrap","let y = u32(200000); let k = loop (i=usize(0), a=u32(1)) { if (i < n) { let b = a * u32(3); continue(i+usize(1), b); } else { break a; } }; usize(k)")
w("bad_div","loop (i=usize(0), d=n) { let q = usize(100) / d; if (i<usize(3)) { continue(i+usize(1), d); } else { break q; } }")
w("bad_div2","if (n == usize(0)) { return n; } else { unit }; loop (i=usize(0), d=n) { let q = usize(100) / d; if (i<usize(3)) { continue(i+usize(1), d / usize(2)); } else { break q; } }")
w("ok_div","if (n == usize(0)) { return n; } else { unit }; loop (i=usize(0), d=n) { let q = usize(100) / d; if (i<usize(3)) { continue(i+usize(1), d + (usize(5) % d) - (usize(5) % d)); } else { break q; } }".replace("d + (usize(5) % d) - (usize(5) % d)","d"))
# nested loops: inner relies on outer relation later broken
w("bad_nest",G+"loop (i=usize(0), a=n) { let k = loop (j=usize(0)) { if (j < a) { let e = read(element(s,j)); continue(j+usize(1)); } else { break j; } }; if (i<usize(3)) { continue(i+usize(1), len(t)); } else { break k; } }")
w("bad_nest2",G+"loop (i=usize(0), a=n, b=n) { let k = loop (j=a) { if (j < b) { let e = read(element(s,j)); continue(j+usize(1)); } else { break j; } }; let q = len(s) - k; if (i<usize(3)) { if (k < len(t)) { continue(i+usize(1), k + usize(1), b); } else { break k; } } else { break q; } }")
w("ok_nest",G+"let k = loop (i=usize(0), a=n) { let r = loop (j=usize(0)) { if (j < a) { let e = read(element(s,j)); if (e == u8(0)) { break j; } else { continue(j+usize(1)); } } else { break j; } }; break r; }; len(s) - k")
w("bad_loopres","let k = loop (i=usize(0)) { if (i < len(s)) { continue(i + usize(1)); } else { break i + usize(1); } }; len(s) - k")
w("bad_loopres2","let k = loop (i=n) { if (i < len(s)) { continue(i + usize(1)); } else { break i; } }; len(s) - k")
# signed
w("bad_signed","let k = loop (i=i32(5)) { let u = usize(i); if (u < len(s)) { continue(i - i32(1)); } else { break u; } }; k")
w("bad_signed2","if (len(s) > usize(4)) { return usize(0); } else { unit }; let k = loop (i=i32(5), j=i32(0)) { let u = usize(i); if (j < i32(9)) { continue(i - i32(1), j + i32(1)); } else { break u; } }; k")
def many(N):
    return "".join(f"let z{i} = n % usize({i+2}); if (z{i} <= len(t)) {{ unit }} else {{ return usize(0); }}; " for i in range(N))+"let m = loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == u8(0)) { break i; } else { continue(i + usize(1)); } } else { break i; } }; loop (j = m) { if (usize(0) < j) { let d = j - usize(1); let e = read(element(s, d)); continue(d); } else { break m; } }"
def crowd(N):
    p="".join(f", a{i} = usize({i})" for i in range(N)); q="".join(f", a{(i+1)%N}" for i in range(N))
    return G+f"loop (i=usize(0), a=n, b=usize(0){p}) {{ let q = len(s)-a; if (i<usize(3)) {{ continue(i+usize(1), b, a{q}); }} else {{ break q; }} }}"
for N in (4,8,12,16,24,48): w(f"t_many{N:02}",many(N)); 
for N in (1,2,4,5,6): w(f"t_crowd{N:02}",crowd(N))
