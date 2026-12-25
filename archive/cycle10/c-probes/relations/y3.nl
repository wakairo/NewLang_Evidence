fn f(s: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {
  if (off <= usize(8)) { let room = usize(8) - off;
  if (i < room) { let at = off + i; loan_read(at) { |q| unit }; read(element(array_span(s), at)) } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { unit }
