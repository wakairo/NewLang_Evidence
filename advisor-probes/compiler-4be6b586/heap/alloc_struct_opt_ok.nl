struct Buf { d: HeapArray<u8>, n: usize }
fn make(n: usize) -> Option<Buf> { match try_heap_array<u8>(n) { None => { Option<Buf>::None }, Some(b) => { Option<Buf>::Some(Buf { d: b, n: usize(0) }) }, } }
fn main() -> unit {
match make(usize(4)) { None => { unit }, Some(t) => { let Buf { d, n } = t; release_heap(d) }, };
 unit }
