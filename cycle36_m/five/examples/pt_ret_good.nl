unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<read,S>) -> ptr<S> { ptr_from_ref(s) }
export(c) fn go(a: u8) -> u8 { let v = S { a: u8(3), b: u8(5) }; let q = loan_read(v) { |w| f(w) }; v@a }
