export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 if (n <= len(a) && n <= len(o)) { loop (i = usize(0), k = usize(0)) {
   if (i < n) { let x = read(element(a, i));
     if (x == u8(32)) { continue(i + usize(1), k + usize(1) + usize(1)); } else { store(element(o, k), x); continue(i + usize(1), k + usize(1)); } } else { return k; } } } else { usize(0) }
}
fn main() -> unit { unit }
