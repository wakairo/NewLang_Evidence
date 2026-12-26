struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn send(d: HeapArray<u8>, ready: bool) -> Sent { if (ready) { let n = loan_read(d) { |r| len(array_span(r)) }; release_heap(d); Sent::Done(n) } else { Sent::Refused(Uns { data: d, code: i32(11) }) } }
fn sod(d: HeapArray<u8>, ready: bool) -> bool { match send(d, ready) { Done(n) => { true }, Refused(u) => { let Uns { data, code } = u; release_heap(data); false }, } }
fn main() -> unit { }
