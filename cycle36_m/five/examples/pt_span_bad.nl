unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<read,S>) -> u8 { let p = ptr_from_ref(s); read(s@a) }
fn g(z: span<read,S>) -> u8 { if (usize(0) < len(z)) { f(element(z, usize(0))) } else { u8(0) } }
export(c) fn go(a: u8) -> u8 { let v = S { a: u8(3), b: a }; loan_read(v) { |w| f(w) } }
