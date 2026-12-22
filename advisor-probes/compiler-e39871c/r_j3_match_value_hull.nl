sum M { A, B, C, }
fn f(a: ref<read,Array<u8,4>>, m: M) -> u8 { let i = match m { A => { usize(1) }, B => { usize(3) }, C => { usize(2) }, }; read(element(array_span(a), i)) }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(a) { |r| f(r, M::B) }; assert(z == u8(4)); unit }
