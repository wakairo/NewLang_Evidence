fn see(x: u8) -> unit { unit }
struct P { a: usize, b: usize }
fn room2(o: usize, k: usize) -> usize { if (o <= usize(8)) { usize(8) - o } else { usize(0) } }
fn f(s: ref<read,Array<u8,8>>, off: usize, n: usize, k: usize, c: bool) -> unit { let t = array_span(s); if (off <= usize(8)) { let r1 = room2(off,k); let room = room2(k,off); if (n < room) { see(read(element(t,off + n))) } else { unit } } else { unit } }
fn main() -> unit { unit }
