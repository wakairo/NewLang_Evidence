unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<read,S>) -> ptr<S> { ptr_from_ref(s) }
export(c) fn go(a: u8) -> u8 { let t = Array<S,1>{S { a: u8(3), b: a }}; let q = loan_read(t) { |w| f(element(array_span(w), usize(0))) }; u8(0) }
