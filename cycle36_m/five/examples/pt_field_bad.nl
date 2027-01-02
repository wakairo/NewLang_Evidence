unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<read,S>) -> u8 { let p = ptr_from_ref(s); read(s@a) }
fn g(z: ref<read,Z>) -> u8 { f(z@s) }
export(c) fn go(a: u8) -> u8 { let z = Z { s: S { a: u8(3), b: a }, k: a }; let t = Array<Z,1>{z}; loan_read(t) { |w| g(element(array_span(w), usize(0))) } }
