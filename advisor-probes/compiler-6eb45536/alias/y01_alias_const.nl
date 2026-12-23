fn g(p: ref<write,Array<u8,5>>, q: ref<write,Array<u8,5>>) -> u8 { store(element(array_span(q), usize(0)), u8(4)); store(element(array_span(p), usize(0)), u8(0)); let d = read(element(array_span(q), usize(0))); u8(8) / d }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; let z = loan_write(a) { |r| g(r, r) }; unit }
