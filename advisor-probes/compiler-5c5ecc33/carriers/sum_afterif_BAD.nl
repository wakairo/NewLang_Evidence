fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {
 let s = array_span(a);
 if (off <= usize(8)) {
  if (i < usize(8)) { let v = off + i; let z = if (c) { u8(1) } else { u8(2) };
  if (v <= usize(8)) { read(element(s, v)) } else { u8(0) } } else { u8(0) }
 } else { u8(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(3), true) }; assert(x == u8(6)); unit }
