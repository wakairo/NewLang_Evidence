fn f(p: span<read,usize>, q: span<write,usize>) -> u8 {
 let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)};
 if (usize(0) < len(p)) { if (usize(0) < len(q)) {
  let k = read(element(p, usize(0)));
  if (k < usize(4)) {
   store(element(q, usize(0)), usize(99));
   let h = read(element(p, usize(0)));
   loan_read(a) { |r| read(element(array_span(r), h)) }
  } else { u8(0) }
 } else { u8(0) } } else { u8(0) }
}
fn main() -> unit { unit }
