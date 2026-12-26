struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn send(d: HeapArray<u8>) -> Two { Two::R(d) } fn f(a: HeapArray<u8>) -> u8 { let t = send(a); let v = loan_read(a) { |r| read(element(array_span(r), usize(0))) }; match t { L(x) => { release_heap(x); }, R(y) => { release_heap(y); }, N => { }, }; v }
fn main() -> unit { }
