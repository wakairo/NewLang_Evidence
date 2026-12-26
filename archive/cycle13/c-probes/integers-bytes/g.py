def w(n,s): open(n+".nl","w").write(s)
A="fn main() -> unit { let a = Array<u8,3>{u8(1), u8(2), u8(3)}; let b = Array<u8,1>{u8(7)}; loan_write(a) { |r| %s }; }\n"
# swap then use stale fact
w("bad_swap_fact","""fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(1) < len(s)) { let x = read(element(s, usize(0)));
  if (x < len(t)) { if (c) { swap(element(s, usize(0)), element(s, usize(1))); } else { unit }; read(element(t, read(element(s, usize(0))))) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
""")
w("bad_swap_last","""fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(0) < len(s)) { let l = len(s) - usize(1); let x = read(element(s, usize(0)));
  if (x < len(t)) { if (c) { swap(element(s, usize(0)), element(s, l)); } else { unit }; read(element(t, read(element(s, usize(0))))) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
""")
w("ok_reread","""fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(0) < len(s)) { let l = len(s) - usize(1);
  if (c) { swap(element(s, usize(0)), element(s, l)); } else { unit }; let x = read(element(s, usize(0))); if (x < len(t)) { read(element(t, x)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let a = Array<usize,1>{usize(0)}; let b = Array<u8,1>{u8(7)}; loan_write(a) { |r| loan_read(b) { |q| let z = f(array_span(r), array_span(q), true); assert(z == u8(7)); }; }; }
""")
# concrete call: length1 swap with a stale fact in main
w("bad_main","""fn sw(s: span<write,usize>, i: usize, j: usize) -> unit { if (i < len(s)) { if (j < len(s)) { swap(element(s,i), element(s,j)); } else { unit } } else { unit } }
fn main() -> unit { let a = Array<usize,2>{usize(0), usize(5)}; let b = Array<u8,1>{u8(7)}; loan_write(a) { |r| loan_read(b) { |q| let s = array_span(r); sw(s, usize(0), usize(1)); let z = read(element(array_span(q), read(element(s, usize(0))))); }; }; }
""")
# conversions
for n,c,src,dst in [("bad_conv","n <= usize(256)","usize","u8"),("ok_conv","n <= usize(255)","usize","u8"),("bad_conv_i8","n <= usize(128)","usize","i8"),("ok_conv_i8","n <= usize(127)","usize","i8")]:
    w(n,f"fn f(now: usize, n: usize) -> {dst} {{ if ({c}) {{ if (now <= n) {{ {dst}(now) }} else {{ {dst}(0) }} }} else {{ {dst}(0) }} }}\nfn main() -> unit {{ let x = f(usize(7), usize(9)); assert(x == {dst}(7)); }}\n")
w("bad_conv_neg","fn f(now: i32, n: i32) -> u8 { if (n <= i32(255)) { if (now <= n) { u8(now) } else { u8(0) } } else { u8(0) } }\nfn main() -> unit { unit }\n")
w("ok_byte","fn f(b: byte) -> u8 { u8(b) }\nfn g(x: u8) -> byte { byte(x) }\nfn main() -> unit { let y = f(g(u8(200))); assert(y == u8(200)); }\n")
w("bad_byte_idx","fn f(b: byte, t: span<read,u8>) -> u8 { if (len(t) == usize(255)) { read(element(t, usize(u8(b)))) } else { u8(0) } }\nfn main() -> unit { unit }\n")
w("ok_byte_idx","fn f(b: byte, t: span<read,u8>) -> u8 { if (len(t) == usize(256)) { let k = u8(b); let i = usize(k); read(element(t, i)) } else { u8(0) } }\nfn main() -> unit { unit }\n")
w("bad_byte_idx2","fn f(b: byte, t: span<read,u8>) -> u8 { if (len(t) == usize(255)) { let k = u8(b); let i = usize(k); read(element(t, i)) } else { u8(0) } }\nfn main() -> unit { unit }\n")
w("bad_nomain","fn f(t: span<read,u8>) -> u8 { read(element(t, usize(0))) }\n")
w("ok_nomain","fn f(t: span<read,u8>) -> u8 { if (usize(0) < len(t)) { read(element(t, usize(0))) } else { u8(0) } }\n")
# shared state between exports and main: export f bad, main fine
w("bad_export_main","export(c) fn z(nonnull t: span<read,u8>) -> u8 { read(element(t, usize(0))) }\nfn main() -> unit { unit }\n")
w("bad_main_export","export(c) fn a(x: u8) -> u8 { x }\nfn main() -> unit { let a1 = Array<u8,1>{u8(1)}; loan_read(a1) { |r| let q = read(element(array_span(r), usize(1))); }; }\n")
w("bad_main_leak","export(c) fn a(x: u8) -> u8 { x }\nfn main() -> unit { let h = try_heap_array<u8>(usize(3)); match h { None => { unit }, Some(b) => { unit } } }\n")
