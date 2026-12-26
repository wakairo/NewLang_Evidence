struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn g(a: HeapArray<u8>) -> unit { release_heap(a); } fn r(t: Two) -> Two { t } fn h() -> u8 { match mk(usize(5)) { None => { u8(0) }, Some(a) => { let t = r(Two::L(a)); match t { L(x) => { let v = loan_read(x) { |s| read(element(array_span(s), usize(3))) }; release_heap(x); v }, R(y) => { release_heap(y); u8(0) }, N => { u8(0) }, } }, } }
fn main() -> unit { }
