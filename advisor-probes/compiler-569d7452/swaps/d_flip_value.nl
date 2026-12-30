struct Pair { front: HeapArray<u8>, back: HeapArray<u8> }
fn flip(p: Pair) -> Pair { let Pair { front, back } = p; Pair { front: back, back: front } }
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
  match try_heap_array<u8>(usize(4)) { None => { release_heap(a) }, Some(b) => {
   let p = flip(flip(Pair { front: a, back: b })); let Pair { front, back } = p; release_heap(front); release_heap(back) }, } }, } }
