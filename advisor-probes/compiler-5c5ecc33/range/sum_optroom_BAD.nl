fn room_of(off: usize) -> Option<usize> { if (off <= usize(8)) { Option<usize>::Some(usize(8) - off) } else { Option<usize>::None } }
fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {
 let s = array_span(a);
 match room_of(off) { None => { u8(0) }, Some(room) => { if (i <= room) { read(element(s, off + i)) } else { u8(0) } }, }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3)) }; assert(x == u8(6)); unit }
