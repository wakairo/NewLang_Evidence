export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 if (n < len(a)) { let r = loop (i = usize(0), k = usize(0)) { if (i < n) { if (read(element(a, i)) == u8(9)) { continue(i + usize(1), i); } else { continue(i + usize(1), k); } } else { break k + usize(2); } };
 let x = read(element(a, r)); if (x == u8(0)) { usize(1) } else { usize(2) } } else { usize(0) }
}
fn main() -> unit { unit }
