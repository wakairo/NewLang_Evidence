export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 let r = loop (i = usize(0), k = usize(0)) { if (i < n) { if (k < i) { continue(i + usize(1), k + usize(1)); } else { continue(i + usize(1), k); } } else { break k; } };
 let x = read(element(a, r)); if (n < len(a)) { if (x == u8(0)) { usize(1) } else { usize(2) } } else { usize(0) }
}
fn main() -> unit { unit }
