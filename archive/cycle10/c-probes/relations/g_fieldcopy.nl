fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); if (off <= usize(8)) { let p = P { a: usize(8) - off, b: k }; let q = p; let P { a: ra, b: rb } = q; let room = ra; if (n < room) { see(read(element(t,off + n))) } else { unit } } else { unit } }
fn main() -> unit { unit }
