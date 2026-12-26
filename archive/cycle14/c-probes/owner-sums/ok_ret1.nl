struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done(usize), Refused(Uns), }
sum Two { L(HeapArray<u8>), R(HeapArray<u8>), N, }
fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn f(b: bool, c: bool) -> Sent { match mk(usize(3)) { None => { return Sent::Done(usize(0)); }, Some(h) => { if (b) { release_heap(h); return Sent::Done(usize(1)); } else { return Sent::Refused(Uns { data: h, code: i32(1) }); } }, } }
fn main() -> unit { }
