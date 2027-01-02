unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<read,S>) -> u8 { let p = ptr_from_ref(s); read(s@a) }
export(c) fn go(a: u8) -> u8 { let t = Array<S,2>{S { a: u8(3), b: a }, S { a: u8(3), b: a }}; loan_read(t) { |w| f(element(array_span(w), usize(1))) } }
