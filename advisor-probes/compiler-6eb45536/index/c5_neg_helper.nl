fn set(a: ref<write,Array<u8,5>>, i: usize) -> unit { loop (k = i) { if (k < usize(5)) { store(element(array_span(a), k), u8(0)); break unit; } else { break unit; } } }
fn f(i: usize) -> u8 { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; loan_write(a) { |r| set(r, i) }; let d = loan_read(a) { |r| read(element(array_span(r), usize(1))) }; u8(9) / d }
fn main() -> unit { unit }
