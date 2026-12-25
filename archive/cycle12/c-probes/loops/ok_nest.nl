export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 if (n < len(a)) { loop (i = usize(0)) { if (i < n) { let e = loop (j = i) { if (j < n) { if (read(element(a, j)) == u8(0)) { break j; } else { continue(j + usize(1)); } } else { break j; } };
   let x = read(element(a, e)); if (e < n) { continue(e + usize(1)); } else { return e; } } else { return i; } } } else { usize(0) }
}
fn main() -> unit { unit }
