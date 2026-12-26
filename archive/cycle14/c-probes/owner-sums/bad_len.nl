struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(a: HeapArray<u8>, c: bool) -> u8 { match mk(usize(2)) { None => { release_heap(a); u8(0) }, Some(h) => { let t = if (c) { release_heap(a); Two::L(h) } else { release_heap(h); Two::L(a) }; match t { L(x) => { let v = loan_read(x) { |r| read(element(array_span(r), usize(1))) }; release_heap(x); v }, R(y) => { release_heap(y); u8(0) }, N => { u8(0) }, } }, } }
fn main() -> unit { }
