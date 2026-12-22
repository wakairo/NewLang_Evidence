struct S { v: u8, w: u8 }
fn setif(p: ref<write,u8>, c: bool) -> unit { if (c) { store(p, u8(5)) } else { unit } }
fn main() -> unit { let s = S { v: u8(1), w: u8(2) }; let u = loan_write(s@v) { |w| setif(w, true) }; assert(s@v == u8(5)); unit }
