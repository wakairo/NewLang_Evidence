struct R { off: usize, i: usize }
fn f(a: ref<read,Array<u8,8>>, q: R) -> u8 {
 let s = array_span(a); let R { off, i } = q;
 if (off <= usize(8)) { let room = usize(8) - off; if (i <= room) { read(element(s, off + i)) } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, R { off: usize(2), i: usize(3) }) }; assert(x == u8(6)); unit }
