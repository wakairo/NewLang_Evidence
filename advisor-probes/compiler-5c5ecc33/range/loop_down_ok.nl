fn f(a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {
 let s = array_span(a);
 if (n <= usize(8)) { loop (i = n, t = m32(0)) { if (i > usize(0)) { let v = read(element(s, i - usize(1))); continue(i - usize(1), t + m32(1)); } else { break t; } } } else { m32(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(0), usize(3)) }; assert(x == m32(3)); unit }
