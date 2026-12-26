struct T { x: u32 }
struct S { t: T, n: u8 }
fn h(t: ref<read,T>) -> u32 { let v = read(t); v@x }
fn g(s: ref<read,S>) -> u32 { h(s@t) }
fn main() -> unit { let s = S { t: T { x: u32(1) }, n: u8(0) }; let r = loan_read(s) { |w| g(w) }; assert(r == u32(1)) }
