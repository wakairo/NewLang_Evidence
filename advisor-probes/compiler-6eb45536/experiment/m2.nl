fn f(i: usize) -> u8 { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; if (i < usize(5)) { loan_write(a) { |r| store(element(array_span(r), i), u8(0)) }; unit } else { unit }; let d = loan_read(a) { |r| read(element(array_span(r), usize(1))) }; u8(9) / d }
fn main() -> unit { unit }
