struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn make(n: usize, m: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn free2(p: Pair) -> unit { let Pair { a, b } = p; release_heap(a); release_heap(b) }
fn main() -> unit {
let a = match try_heap_array<u8>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
let b = match try_heap_array<u8>(usize(4)) { None => { release_heap(a); return unit; }, Some(g) => { g }, };
let p = Pair { a: a, b: b }; free2(p);
 unit }
