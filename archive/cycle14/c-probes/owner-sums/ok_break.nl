struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f() -> unit { let t = loop (i = usize(0)) { if (i == usize(3)) { break mk(usize(2)); } else { continue(i + usize(1)); } }; match t { None => { }, Some(h) => { release_heap(h); }, } }
fn main() -> unit { }
