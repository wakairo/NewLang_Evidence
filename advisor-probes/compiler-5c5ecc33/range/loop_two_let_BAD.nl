fn f(a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {
 let s = array_span(a);
 if (off <= usize(8)) { let room = usize(8) - off; if (n <= room) { let c = loop (i = usize(0), t = m32(0)) { if (i < n) { let v = read(element(s, off + i)); continue(i + usize(1), t + m32(1)); } else { break t; } }; let d = loop (i = usize(0), t = m32(0)) { if (i <= n) { let v = read(element(s, off + i)); continue(i + usize(1), t + m32(1)); } else { break t; } }; c + d } else { m32(0) } } else { m32(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3)) }; assert(x == m32(6)); unit }
