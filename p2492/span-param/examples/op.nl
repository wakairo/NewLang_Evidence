fn sum1(o: Option<span<read,u8>>) -> usize {
  match o { None => { usize(99) }, Some(s) => { len(s) }, }
}
fn main() -> unit {
  let a = Array<u8,3>{u8(1), u8(2), u8(3)};
  let n = loan_read(a) { |r| sum1(Option<span<read,u8>>::Some(array_span(r))) };
  let e = loan_read(a) { |r| sum1(Option<span<read,u8>>::Some(subspan(array_span(r), usize(1), usize(0)))) };
  let z = sum1(Option<span<read,u8>>::None);
  assert(n == usize(3)); assert(e == usize(0)); assert(z == usize(99));
  unit
}
