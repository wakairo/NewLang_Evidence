fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); let a = if (c) { let q = n % usize(8); q } else { k }; see(read(element(t,a))) }
fn main() -> unit { unit }
