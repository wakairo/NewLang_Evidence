struct St { off: usize, n: usize }
fn g(a: ref<read,Array<u8,8>>, q: ref<read,St>, i: usize) -> u8 { let s = array_span(a); let o = read(q@off); if (o <= usize(8)) { let room = usize(8) - o; if (i <= room) { read(element(s, o + i)) } else { u8(0) } } else { u8(0) } }
fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {
 let s = array_span(a);
 let q = St { off: off, n: i }; loan_read(q) { |p| g(a, p, i) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3), true) }; assert(x == u8(6)); unit }
