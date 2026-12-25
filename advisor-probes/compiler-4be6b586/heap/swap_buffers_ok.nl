struct Dbl { front: HeapArray<u8>, back: HeapArray<u8> }
fn flip(d: Dbl) -> Dbl { let Dbl { front, back } = d; Dbl { front: back, back: front } }
fn main() -> unit {
let a = match try_heap_array<u8>(usize(3)) { None => { return unit; }, Some(g) => { g }, };
let b = match try_heap_array<u8>(usize(3)) { None => { release_heap(a); return unit; }, Some(g) => { g }, };
let d = Dbl { front: a, back: b }; let e = flip(d); let Dbl { front, back } = e; release_heap(front); release_heap(back);
 unit }
