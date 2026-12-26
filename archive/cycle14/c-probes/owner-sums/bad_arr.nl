struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>, b: HeapArray<u8>) -> unit { let z = Array<Two,2>{Two::L(a), Two::L(b)}; }
fn main() -> unit { }
