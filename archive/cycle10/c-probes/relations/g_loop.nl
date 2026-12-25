fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); if (off <= usize(8)) { let room = loop (i = usize(0)) { if (i < k) { if (c) { break usize(8) - off; } else { continue(i + usize(1)); } } else { break usize(0); } }; if (n < room) { see(read(element(t,off + n))) } else { unit } } else { unit } }
fn main() -> unit { unit }
