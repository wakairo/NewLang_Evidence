struct T { x: u32 }
struct S { t: T, n: u8 }
fn g(s: ref<write,S>) -> u32 { store(s@t, T { x: u32(3) }); let t = read(s@t); t@x }
fn main() -> unit { let s = S { t: T { x: u32(1) }, n: u8(0) }; let r = loan_write(s) { |w| g(w) }; assert(r == u32(3)) }
