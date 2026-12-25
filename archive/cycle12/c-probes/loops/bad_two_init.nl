export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 if (n <= len(o)) { loop (lo = usize(0), hi = n + usize(1)) { if (lo < hi) { let x = read(element(o, lo)); let y = read(element(o, hi - usize(1)));
   store(element(o, lo), y); store(element(o, hi - usize(1)), x); continue(lo + usize(1), hi - usize(1)); } else { return lo; } } } else { usize(0) }
}
fn main() -> unit { unit }
