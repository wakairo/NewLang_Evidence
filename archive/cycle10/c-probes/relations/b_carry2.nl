fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); if (off <= usize(8)) { loop (o = off, r = usize(8) - off) { if (o < usize(8)) { if (n < r) { see(read(element(t,o + n))); continue(o + usize(1), r); } else { return unit; } } else { return unit; } } } else { unit } }
fn main() -> unit { unit }
