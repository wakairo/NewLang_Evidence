struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
sum M { H(HeapArray<u8>), A(LifetimeDomain), } fn f() -> unit { }
fn main() -> unit { }
