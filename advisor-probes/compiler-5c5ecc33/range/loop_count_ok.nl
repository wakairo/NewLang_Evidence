fn f(a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {
 let s = array_span(a);
 loop (i = usize(0), k = usize(0)) { if (i < usize(8)) { if (read(element(s, i)) == u8(3)) { if (k < usize(8)) { let v = read(element(s, k)); continue(i + usize(1), k + usize(1)); } else { break m32(9); } } else { continue(i + usize(1), k); } } else { break m32(1); } }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(0), usize(3)) }; assert(x == m32(1)); unit }
