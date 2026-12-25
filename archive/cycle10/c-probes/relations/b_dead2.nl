fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); let a = if (c) { if (n < usize(8)) { n } else { usize(0) } } else { usize(0) }; see(read(element(t,n))) }
fn main() -> unit { unit }
