export(c) fn f(nonnull a: span<read,u8>, nonnull o: span<write,u8>, n: usize) -> usize {

 if (n < len(a)) { loop (i = usize(0), j = n) { if (j > usize(0)) { let x = read(element(a, i)); continue(j, i + usize(1)); } else { return i; } } } else { usize(0) }
}
fn main() -> unit { unit }
