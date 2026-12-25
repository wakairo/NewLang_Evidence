fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {
 let s = array_span(a);
 if (off > usize(8)) { return u8(0); } else { unit };
 let room = usize(8) - off;
 if (i >= room) { return u8(0); } else { unit };
 read(element(s, off + i))
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3)) }; assert(x == u8(6)); unit }
