struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>) -> unit { let t = loop (i = usize(0)) { if (i == usize(3)) { break Two::L(a); } else { if (i == usize(4)) { break Two::N; } else { continue(i + usize(1)); } } }; match t { L(x) => { release_heap(x); }, R(y) => { release_heap(y); }, N => { }, } }
fn main() -> unit { }
