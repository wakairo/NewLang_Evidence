fn sum1(o: Option<span<read,u8>>) -> usize {
  match o { None => { usize(99) }, Some(s) => { if (usize(0) < len(s)) { let b = read(element(s, usize(0))); if (b == u8(1)) { usize(1) } else { usize(2) } } else { usize(0) } }, }
}
fn main() -> unit { let z = sum1(Option<span<read,u8>>::None); assert(z == usize(99)); unit }
