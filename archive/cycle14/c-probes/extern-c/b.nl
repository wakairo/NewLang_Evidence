unchecked extern(c) fn cfill(p: span<write,u8>) -> i32;
struct Uns { data: HeapArray<u8>, code: i32 }
sum Sent { Done, Refused(Uns), }
fn fill(s: Sent) -> Sent { match s { Done => { Sent::Done }, Refused(u) => { let Uns { data, code } = u; let k = loan_write(data) { |r| cfill(array_span(r)) }; Sent::Refused(Uns { data: data, code: k }) }, } }
export(c) fn go(n: usize) -> i32 { match try_heap_array<u8>(n) { None => { i32(-1) }, Some(h) => { match fill(Sent::Refused(Uns { data: h, code: i32(0) })) { Done => { i32(-2) }, Refused(u) => { let Uns { data, code } = u; release_heap(data); code }, } }, } }
