import os
def w(n,b,sig="nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize",r="usize"):
    open(n+".nl","w").write(f"export(c) fn f({sig}) -> {r} {{\n{b}\n}}\nfn main() -> unit {{ unit }}\n")
filt=lambda init="usize(0)",g="n <= len(a) && n <= len(o)",c1="continue(i + usize(1), k + usize(1))",c2="continue(i + usize(1), k)",idx="k": f"""
 if ({g}) {{ loop (i = usize(0), k = {init}) {{
   if (i < n) {{ let x = read(element(a, i));
     if (x == u8(32)) {{ {c2}; }} else {{ store(element(o, {idx}), x); {c1}; }} }} else {{ return k; }} }} }} else {{ usize(0) }}"""
w("ok_filter",filt())
w("bad_filter_init",filt(init="usize(1)"))
w("bad_filter_two",filt(c1="continue(i + usize(1), k + usize(2))"))
w("bad_filter_c2",filt(c2="continue(i + usize(1), k + usize(1) + usize(1))"))
w("bad_filter_noout",filt(g="n <= len(a)"))
w("bad_filter_reset",filt(c2="continue(usize(0), k)"))
w("bad_filter_idx",filt(idx="k + usize(1)"))
w("bad_filter_stay",filt(c2="continue(i, k + usize(1))"))
# two ends
two=lambda init="n",c="lo < hi",step="continue(lo + usize(1), hi - usize(1))",g="n <= len(o)": f"""
 if ({g}) {{ loop (lo = usize(0), hi = {init}) {{ if ({c}) {{ let x = read(element(o, lo)); let y = read(element(o, hi - usize(1)));
   store(element(o, lo), y); store(element(o, hi - usize(1)), x); {step}; }} else {{ return lo; }} }} }} else {{ usize(0) }}"""
w("ok_two",two()); w("bad_two_init",two(init="n + usize(1)")); w("bad_two_cond",two(c="lo <= hi")); w("bad_two_step",two(step="continue(lo + usize(1), hi + usize(1))")); w("bad_two_guard",two(g="n <= len(a)"))
w("bad_two_sub",two(step="continue(lo + usize(1), hi - usize(2))",c="lo < hi"))
# condition only later
w("bad_later","""
 let r = loop (i = usize(0), k = usize(0)) { if (i < n) { if (k < i) { continue(i + usize(1), k + usize(1)); } else { continue(i + usize(1), k); } } else { break k; } };
 let x = read(element(a, r)); if (n < len(a)) { usize(x == u8(0)) } else { usize(0) }""".replace("usize(x == u8(0))","if (x == u8(0)) { usize(1) } else { usize(2) }"))
w("ok_after","""
 if (n < len(a)) { let r = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(a, i)) == u8(9)) { continue(i + usize(1), i); } else { continue(i + usize(1), k); } } else { break k; } };
 let x = read(element(a, r)); if (x == u8(0)) { usize(1) } else { usize(2) } } else { usize(0) }""")
w("bad_after","""
 if (n < len(a)) { let r = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(a, i)) == u8(9)) { continue(i + usize(1), i); } else { continue(i + usize(1), k); } } else { break k + usize(2); } };
 let x = read(element(a, r)); if (x == u8(0)) { usize(1) } else { usize(2) } } else { usize(0) }""")
# stored length changes
w("bad_mem","""
 if (read(m) <= len(a)) { loop (i = usize(0)) { if (i < read(m)) { store(m, usize(100)); let x = read(element(a, i)); continue(i + usize(1)); } else { return i; } } } else { usize(0) }""","nonnull a: span<read,u8>, nonnull m: ref<write,usize>")
# swap roles of params
w("bad_swap","""
 if (n < len(a)) { loop (i = usize(0), j = n) { if (j > usize(0)) { let x = read(element(a, i)); continue(j, i + usize(1)); } else { return i; } } } else { usize(0) }""")
# nested
w("bad_nest","""
 if (n <= len(a)) { loop (i = usize(0)) { if (i < n) { let e = loop (j = i) { if (j < n) { if (read(element(a, j)) == u8(0)) { break j; } else { continue(j + usize(1)); } } else { break j; } };
   let x = read(element(a, e)); continue(e + usize(1)); } else { return i; } } } else { usize(0) }""")
w("ok_nest","""
 if (n < len(a)) { loop (i = usize(0)) { if (i < n) { let e = loop (j = i) { if (j < n) { if (read(element(a, j)) == u8(0)) { break j; } else { continue(j + usize(1)); } } else { break j; } };
   let x = read(element(a, e)); if (e < n) { continue(e + usize(1)); } else { return e; } } else { return i; } } } else { usize(0) }""")
