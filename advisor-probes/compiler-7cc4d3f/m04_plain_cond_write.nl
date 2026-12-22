fn setif(p: ref<write,u8>, c: bool) -> unit { if (c) { store(p, u8(5)) } else { unit } }
fn main() -> unit { let a = u8(1); let u = loan_write(a) { |w| setif(w, true) }; assert(a == u8(5)); unit }
