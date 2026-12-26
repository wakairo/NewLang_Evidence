fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(0) < len(s)) { let l = len(s) - usize(1);
  if (c) { swap(element(s, usize(0)), element(s, l)); } else { unit }; let x = read(element(s, usize(0))); if (x < len(t)) { read(element(t, x)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let a = Array<usize,1>{usize(0)}; let b = Array<u8,1>{u8(7)}; loan_write(a) { |r| loan_read(b) { |q| let z = f(array_span(r), array_span(q), true); assert(z == u8(7)); }; }; }
