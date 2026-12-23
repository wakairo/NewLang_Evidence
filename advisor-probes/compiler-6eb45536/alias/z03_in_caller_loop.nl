fn set(a: ref<write,Array<u8,5>>, i: usize) -> unit { if (i < usize(5)) { store(element(array_span(a), i), u8(9)); unit } else { unit } }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; loan_write(a) { |r| loop (k = usize(0)) { if (k < usize(5)) { set(r, k); continue(k + usize(1)); } else { break unit; } } }; unit }
