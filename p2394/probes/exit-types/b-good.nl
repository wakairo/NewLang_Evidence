sum In { Lo, Hi(u8) }
sum S { A, B(In) }
fn pick(r: ref<read,S>) -> usize { match r { A => { return usize(1); }, B(p) => { match p { Lo => { unit }, Hi(_) => { return usize(2); }, }; unit }, }; usize(1) }
fn main() -> unit { let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let s = S::B(In::Hi(u8(1))); let i = loan_read(s) { |r| pick(r) }; let x = loan_read(a) { |r| read(element(array_span(r), i)) }; assert(x == u8(3)); unit }
