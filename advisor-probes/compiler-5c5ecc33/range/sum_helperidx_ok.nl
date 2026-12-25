fn at(s: ref<read,Array<u8,8>>, k: usize) -> u8 { if (k < usize(8)) { read(element(array_span(s), k)) } else { u8(0) } }
fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {
 let s = array_span(a);
 if (off <= usize(8)) { let room = usize(8) - off; if (i < room) { at(a, off + i) } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3)) }; assert(x == u8(6)); unit }
