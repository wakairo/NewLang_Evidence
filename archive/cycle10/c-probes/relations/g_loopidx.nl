fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); let e = loop (i = usize(0)) { if (i < usize(8)) { if (c) { break i; } else { continue(i + usize(1)); } } else { break usize(0); } }; see(read(element(t,e))) }
fn main() -> unit { unit }
