fn h(a: ref<write, Array<u8, 3>>, x: u8) -> u8 { let s = array_span(a); if (x == u8(5)) { return x; } else { unit }; store(element(s, usize(1)), u8(0)); u8(0) }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let z = loan_write(p) { |a| h(a, u8(9)) }; let k = loan_read(p) { |a| read(element(array_span(a), usize(1))) }; let q = u8(9) / k; unit }
