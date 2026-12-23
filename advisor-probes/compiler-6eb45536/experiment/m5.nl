fn set(a: ref<write,Array<u8,5>>, i: usize, v: u8) -> unit { if (i < usize(5)) { store(element(array_span(a), i), v); unit } else { unit } }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; loan_write(a) { |r| set(r, usize(2), u8(0)) }; let x = loan_read(a) { |r| read(element(array_span(r), usize(2))) }; let q = u8(9) / x; unit }
