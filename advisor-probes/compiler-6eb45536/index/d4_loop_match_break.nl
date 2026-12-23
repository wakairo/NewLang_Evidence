sum O { S(u8), N, }
fn nxt(a: ref<read,Array<u8,5>>, i: usize) -> O { if (i < usize(5)) { O::S(read(element(array_span(a), i))) } else { O::N } }
fn f(a: ref<read,Array<u8,5>>) -> u8 { let m = u8(0); loop (i = usize(0)) { match nxt(a, i) { S(v) => { if (m < v) { loan_write(m) { |r| store(r, v) }; unit } else { unit }; if (i < usize(9)) { continue(i + usize(1)); } else { break unit; } }, N => { break unit; }, } }; m }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; let z = loan_read(a) { |r| f(r) }; assert(z == u8(5)); unit }
