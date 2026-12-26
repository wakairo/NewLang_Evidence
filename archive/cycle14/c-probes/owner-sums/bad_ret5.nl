struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>, b: bool) -> unit { if (b) { release_heap(a); return unit; } else { unit }; let x = mk(usize(3)); if (b) { release_heap(a); return unit; } else { match x { None => { release_heap(a); return unit; }, Some(h) => { release_heap(h); release_heap(a); return unit; }, } } }
fn main() -> unit { }
