fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); loop (r = usize(8), i = usize(0)) { if (i < usize(8)) { if (n < r) { see(read(element(t,i + n))); continue(r, i + usize(1)); } else { return unit; } } else { return unit; } } }
fn main() -> unit { unit }
