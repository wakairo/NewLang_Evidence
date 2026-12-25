fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); let a = if (off <= usize(8)) { usize(8) - off } else { usize(8) }; if (n < a) { see(read(element(t,n))); if (off <= usize(8)) { see(read(element(t,off))) } else { unit } } else { unit } }
fn main() -> unit { unit }
