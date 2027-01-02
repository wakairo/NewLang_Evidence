unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
struct Z { s: S, k: u8 }
fn f(s: ref<write,S>) -> u8 { let p = ptr_from_ref(s@b); store(s@a, u8(9)); u8(1) }
export(c) fn go(a: u8) -> u8 { let v = S { a: u8(3), b: u8(5) }; let o = loan_write(v) { |w| f(w) }; v@a + u8(250) }
