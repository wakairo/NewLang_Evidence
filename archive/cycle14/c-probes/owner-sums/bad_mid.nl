struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>, d: bool) -> unit { let u = Uns { data: a, code: if (d) { return unit; } else { i32(1) } }; let Uns { data, code } = u; release_heap(data); }
fn main() -> unit { }
