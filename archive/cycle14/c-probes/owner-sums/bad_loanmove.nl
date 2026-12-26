struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>) -> Two { loan_read(a) { |r| let t = Two::L(a); unit }; Two::N }
fn main() -> unit { }
